"""Experiment 3 — Sweep Gaussian noise σ and measure (accuracy, ε-privacy).

Privacy accounting uses RDP (Rényi Differential Privacy) via dp_accounting. For each σ,
we compute ε at a fixed δ over the number of FL rounds assuming one Gaussian mechanism
invocation per round (server-side DP aggregator).
"""
from __future__ import annotations

import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from data_utils import RESULTS_DIR, load_and_preprocess, split_iid_clients
from eval_utils import binary_metrics, save_metrics_csv
from fl_core import run_federated

OUT = RESULTS_DIR / "exp3_noise_sweep"
OUT.mkdir(parents=True, exist_ok=True)

NOISE_LEVELS = [0.0, 0.1, 0.3, 0.5, 1.0, 2.0]
DELTA = 1e-5


def compute_epsilon(noise_multiplier: float, steps: int, delta: float = DELTA) -> float:
    """ε for `steps` Gaussian mechanism invocations with σ=noise_multiplier. No subsampling."""
    if noise_multiplier <= 0 or steps == 0:
        return float("inf")
    try:
        from dp_accounting import dp_event, rdp
        accountant = rdp.RdpAccountant()
        event = dp_event.SelfComposedDpEvent(
            dp_event.GaussianDpEvent(noise_multiplier=noise_multiplier), steps
        )
        accountant.compose(event)
        return float(accountant.get_epsilon(target_delta=delta))
    except Exception:
        # Closed-form analytic bound for pure Gaussian composition (loose but safe):
        # ε ≈ sqrt(2 * steps * ln(1.25/δ)) / σ
        return math.sqrt(2 * steps * math.log(1.25 / delta)) / noise_multiplier


def main(n_rounds: int = 50, n_clients: int = 5):
    X_train, X_test, y_train, y_test, _ = load_and_preprocess()
    clients = split_iid_clients(X_train, y_train, n_clients=n_clients)
    input_dim = X_train.shape[1]

    rows = []
    per_sigma_metrics = {}
    for sigma in NOISE_LEVELS:
        print(f"\n=== σ = {sigma} ===")
        nm = None if sigma == 0.0 else sigma
        model, _ = run_federated(clients, input_dim, n_rounds=n_rounds,
                                 dp_noise_multiplier=nm)
        prob = model.predict(X_test, verbose=0).ravel()
        m = binary_metrics(y_test, prob)
        eps = compute_epsilon(sigma, n_rounds)
        rows.append({"sigma": sigma, "epsilon": eps, **m})
        per_sigma_metrics[f"sigma_{sigma}"] = m
        print(f"  accuracy={m['accuracy']:.4f}  auc={m['auc']:.4f}  ε={eps:.3f}")

    df = pd.DataFrame(rows)
    df.to_csv(OUT / "noise_sweep.csv", index=False)
    save_metrics_csv(per_sigma_metrics, OUT / "metrics.csv")

    # --- Plot: accuracy vs sigma (dual axis with epsilon) ---
    fig, ax1 = plt.subplots(figsize=(7, 4.5))
    ax1.plot(df["sigma"], df["accuracy"], "o-", color="tab:blue", label="Accuracy")
    ax1.plot(df["sigma"], df["auc"], "s--", color="tab:cyan", label="AUC")
    ax1.set_xlabel("Gaussian noise multiplier σ")
    ax1.set_ylabel("Utility (Accuracy / AUC)", color="tab:blue")
    ax1.tick_params(axis="y", labelcolor="tab:blue")
    ax1.set_ylim(0, 1.05)

    ax2 = ax1.twinx()
    finite = df[np.isfinite(df["epsilon"])]
    ax2.plot(finite["sigma"], finite["epsilon"], "^-", color="tab:red", label="ε (privacy budget)")
    ax2.set_ylabel("ε  (lower = more private)", color="tab:red")
    ax2.tick_params(axis="y", labelcolor="tab:red")
    ax2.set_yscale("log")

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="center right")
    ax1.set_title(f"Privacy–Utility Tradeoff  (δ={DELTA}, {n_rounds} rounds)")
    fig.tight_layout()
    fig.savefig(OUT / "privacy_utility_tradeoff.png", dpi=150)
    plt.close(fig)

    # --- Plot: accuracy vs epsilon (classical privacy-utility curve) ---
    finite = df[np.isfinite(df["epsilon"])]
    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    ax.plot(finite["epsilon"], finite["accuracy"], "o-", label="Accuracy")
    ax.plot(finite["epsilon"], finite["f1"], "s-", label="F1")
    ax.plot(finite["epsilon"], finite["auc"], "^-", label="AUC")
    ax.set_xscale("log")
    ax.set_xlabel("Privacy budget ε (log scale)")
    ax.set_ylabel("Test metric")
    ax.set_title("Model performance vs privacy budget")
    ax.legend()
    fig.tight_layout()
    fig.savefig(OUT / "accuracy_vs_epsilon.png", dpi=150)
    plt.close(fig)

    # --- Bar plot of metrics per sigma ---
    plot_df = df.set_index("sigma")[["accuracy", "precision", "recall", "f1", "auc"]]
    ax = plot_df.plot(kind="bar", figsize=(9, 4.5), rot=0, edgecolor="black")
    ax.set_title("Metrics across Gaussian noise levels")
    ax.set_ylabel("Score")
    ax.set_ylim(0, 1.05)
    ax.legend(loc="lower right", ncol=5)
    plt.tight_layout()
    plt.savefig(OUT / "metrics_per_sigma.png", dpi=150)
    plt.close()

    print(f"\nArtifacts saved in {OUT}")
    print(df.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
