"""Federated Averaging (FedAvg) simulator — pure TensorFlow/Keras.

Why not TFF?
    TensorFlow Federated 0.75–0.87 pins `jaxlib==0.4.14`, which was yanked from
    PyPI. That makes TFF effectively un-installable in our environment, so we
    implement the same algorithm directly. The math is identical — each round
    the server averages client weight-deltas (optionally after L2 clipping +
    Gaussian noise for Differential Privacy), and broadcasts the new global
    weights back to the clients.

Algorithm (McMahan et al. 2017 + Abadi et al. 2016 DP-FedAvg):
    round r = 1 .. R:
        for each client k in parallel:
            w_k <- global_weights
            train w_k locally for E epochs on client data D_k
            delta_k <- w_k - global_weights
            if DP enabled: delta_k <- clip(delta_k, L2_norm=C)
        if DP enabled:
            aggregated = (1/N) * (sum(delta_k) + Normal(0, (sigma*C)^2))
        else:
            aggregated = (1/N) * sum(delta_k)
        global_weights <- global_weights + aggregated
"""
from __future__ import annotations

from typing import Dict, List, Tuple

import numpy as np
import tensorflow as tf

# --- GPU configuration -----------------------------------------------------
# Enable memory-growth so TensorFlow does NOT pre-allocate the entire GPU —
# this lets us safely run many client sub-models + the global model in the
# same process without OOMing an RTX 2000 Ada (16 GB).
for _gpu in tf.config.list_physical_devices("GPU"):
    try:
        tf.config.experimental.set_memory_growth(_gpu, True)
    except RuntimeError:
        pass  # Already initialised — fine to ignore.

# --- Hyperparameters used across experiments -------------------------------
CLIENT_BATCH = 256          # mini-batch size used by each client's local SGD
CLIENT_EPOCHS = 1           # number of local passes per FL round (1 = standard FedAvg)
LEARNING_RATE_CLIENT = 0.01 # SGD learning rate for each client's local trainer
DP_L2_CLIP = 1.0            # L2-norm bound C used for per-client update clipping


def build_keras_model(input_dim: int) -> tf.keras.Model:
    """Small MLP used by BOTH the centralized NN baseline and every FL run.

    Keeping the architecture identical isolates the effect of the training
    procedure (centralized vs federated vs federated+DP) from the effect of
    model capacity — a cleaner experiment.
    """
    model = tf.keras.Sequential(
        [
            tf.keras.layers.Input(shape=(input_dim,)),
            tf.keras.layers.Dense(64, activation="relu"),
            tf.keras.layers.Dense(32, activation="relu"),
            tf.keras.layers.Dense(1, activation="sigmoid"),  # binary classification
        ],
        name="heart_mlp",
    )
    return model


def _clone_and_set_weights(template: tf.keras.Model, weights) -> tf.keras.Model:
    """Create a client-local copy of the global model initialized to `weights`."""
    local = tf.keras.models.clone_model(template)
    local.set_weights(weights)
    # Every client trains locally with plain SGD + binary cross-entropy.
    local.compile(
        optimizer=tf.keras.optimizers.SGD(learning_rate=LEARNING_RATE_CLIENT),
        loss=tf.keras.losses.BinaryCrossentropy(),
        metrics=[tf.keras.metrics.BinaryAccuracy(name="acc")],
    )
    return local


def _weight_delta(new_w, old_w):
    """Element-wise (w_new - w_old); returned as a list of numpy arrays."""
    return [nw - ow for nw, ow in zip(new_w, old_w)]


def _flat_l2_norm(delta) -> float:
    """Global L2 norm of the flattened weight-delta (a vector in R^d)."""
    return float(np.sqrt(sum(float(np.sum(np.square(d))) for d in delta)))


def _clip_delta(delta, clip_norm: float):
    """Scale `delta` so its global L2 norm is at most `clip_norm` (DP-SGD style)."""
    norm = _flat_l2_norm(delta)
    scale = min(1.0, clip_norm / (norm + 1e-12))  # 1e-12 guards zero-norm
    return [d * scale for d in delta]


def _add_gaussian_noise(delta, sigma: float, clip_norm: float, rng: np.random.Generator):
    """Add IID N(0, (sigma*C)^2) noise to each element of `delta`.

    The noise std scales with the clipping bound C — this is the standard
    Gaussian mechanism used in DP-SGD / DP-FedAvg.
    """
    std = sigma * clip_norm
    return [d + rng.normal(loc=0.0, scale=std, size=d.shape).astype(d.dtype) for d in delta]


def run_federated(
    client_data: List[Tuple[np.ndarray, np.ndarray]],
    input_dim: int,
    n_rounds: int = 50,
    dp_noise_multiplier: float | None = None,
    dp_l2_clip: float = DP_L2_CLIP,
    verbose: bool = True,
    seed: int = 42,
) -> Tuple[tf.keras.Model, List[Dict[str, float]]]:
    """Run FedAvg for `n_rounds`. If `dp_noise_multiplier` is set, use DP-FedAvg.

    Args:
        client_data:        List of (X_client, y_client) arrays, one per client.
        input_dim:          Number of input features (for model construction).
        n_rounds:           Number of server rounds (communication rounds).
        dp_noise_multiplier: Gaussian noise multiplier sigma. None/0 disables DP.
        dp_l2_clip:         L2-norm bound C applied to each client's weight-delta.
        verbose:            If True, log loss/accuracy every 5 rounds.
        seed:               RNG seed for the DP noise.

    Returns:
        (trained global Keras model, per-round training-metric history).
    """
    rng = np.random.default_rng(seed)
    n_clients = len(client_data)
    use_dp = dp_noise_multiplier is not None and dp_noise_multiplier > 0

    # Build the single "template" model — holds the global weights across rounds
    global_model = build_keras_model(input_dim)
    global_model.compile(
        optimizer=tf.keras.optimizers.SGD(learning_rate=LEARNING_RATE_CLIENT),
        loss=tf.keras.losses.BinaryCrossentropy(),
        metrics=[tf.keras.metrics.BinaryAccuracy(name="acc")],
    )

    history: List[Dict[str, float]] = []

    for rnd in range(1, n_rounds + 1):
        # Snapshot the current global weights — every client starts from these
        global_w = global_model.get_weights()

        client_deltas = []
        round_losses = []
        round_accs = []

        # ---- Client loop (sequential simulation of parallel training) -----
        for k, (X_k, y_k) in enumerate(client_data):
            # 1. Clone the global model and initialise it with global weights
            local = _clone_and_set_weights(global_model, global_w)

            # 2. Local SGD for E epochs — this is the "client update" step
            hist = local.fit(
                X_k, y_k,
                epochs=CLIENT_EPOCHS,
                batch_size=CLIENT_BATCH,
                verbose=0,
                shuffle=True,
            )
            round_losses.append(hist.history["loss"][-1])
            round_accs.append(hist.history["acc"][-1])

            # 3. Compute the weight-delta that this client contributes
            delta = _weight_delta(local.get_weights(), global_w)

            # 4. Under DP we must bound each client's influence, so clip first
            if use_dp:
                delta = _clip_delta(delta, clip_norm=dp_l2_clip)

            client_deltas.append(delta)
            # NOTE: do NOT call tf.keras.backend.clear_session() here — on GPU
            # it wipes the global_model's compiled graph and forces it to be
            # re-traced every round, which slows training dramatically. Python
            # GC will collect the local clone once `local` goes out of scope.
            del local

        # ---- Server aggregation step --------------------------------------
        # Start with the zero vector (same shape as weights) and average deltas
        aggregated = [np.zeros_like(w) for w in global_w]
        for delta in client_deltas:
            for i, d in enumerate(delta):
                aggregated[i] += d
        # Divide by N to get the mean delta
        aggregated = [a / n_clients for a in aggregated]

        # Under DP we add Gaussian noise AFTER summing & BEFORE dividing —
        # but since Normal/N is equivalent to Normal with rescaled std and we
        # already divided, we add the (scaled) noise here. Keeping the math
        # simple: add noise with std = sigma*C/N so the averaged update has
        # the correct noise variance for the Gaussian mechanism.
        if use_dp:
            effective_sigma = dp_noise_multiplier / n_clients
            aggregated = _add_gaussian_noise(
                aggregated, sigma=effective_sigma, clip_norm=dp_l2_clip, rng=rng
            )

        # Apply the aggregated (possibly noised) update to the global model
        new_global = [w + a for w, a in zip(global_w, aggregated)]
        global_model.set_weights(new_global)

        # ---- Bookkeeping --------------------------------------------------
        avg_loss = float(np.mean(round_losses))
        avg_acc = float(np.mean(round_accs))
        history.append({"round": rnd, "loss": avg_loss, "binary_accuracy": avg_acc})
        if verbose and (rnd == 1 or rnd % 5 == 0 or rnd == n_rounds):
            print(f"  round {rnd:>3}  loss={avg_loss:.4f}  acc={avg_acc:.4f}"
                  + (f"  (DP σ={dp_noise_multiplier})" if use_dp else ""))

    return global_model, history
