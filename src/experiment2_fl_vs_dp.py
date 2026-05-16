"""Experiment 2 — FL with vs without Differential Privacy (Gaussian σ=0.5).

Same data split, same architecture, same number of rounds. The only difference is the
DP aggregator on server-side updates.
"""
from __future__ import annotations

import pandas as pd

from data_utils import RESULTS_DIR, load_and_preprocess, split_iid_clients
from eval_utils import (
    binary_metrics,
    plot_confusion,
    plot_metric_bars,
    plot_roc_multi,
    plot_training_curves,
    save_metrics_csv,
)
from fl_core import run_federated

OUT = RESULTS_DIR / "exp2_fl_vs_dp"
OUT.mkdir(parents=True, exist_ok=True)

DP_SIGMA = 0.5


def main(n_rounds: int = 50, n_clients: int = 5):
    X_train, X_test, y_train, y_test, _ = load_and_preprocess()
    clients = split_iid_clients(X_train, y_train, n_clients=n_clients)
    input_dim = X_train.shape[1]

    # --- FL without DP ---
    print("[1/2] FL (no DP)")
    fl_model, fl_hist = run_federated(clients, input_dim, n_rounds=n_rounds,
                                      dp_noise_multiplier=None)
    fl_prob = fl_model.predict(X_test, verbose=0).ravel()

    # --- FL with DP ---
    print(f"[2/2] FL + DP  (Gaussian σ={DP_SIGMA})")
    dp_model, dp_hist = run_federated(clients, input_dim, n_rounds=n_rounds,
                                      dp_noise_multiplier=DP_SIGMA)
    dp_prob = dp_model.predict(X_test, verbose=0).ravel()

    # --- Metrics ---
    metrics = {
        "FL_no_DP": binary_metrics(y_test, fl_prob),
        f"FL_DP_sigma_{DP_SIGMA}": binary_metrics(y_test, dp_prob),
    }
    df = save_metrics_csv(metrics, OUT / "metrics.csv")
    print("\n", df.round(4))

    # --- Plots ---
    plot_confusion(y_test, (fl_prob >= 0.5).astype(int),
                   "FL — No DP", OUT / "cm_fl.png")
    plot_confusion(y_test, (dp_prob >= 0.5).astype(int),
                   f"FL + DP (σ={DP_SIGMA})", OUT / "cm_fl_dp.png")

    plot_roc_multi(
        [("FL (no DP)", y_test, fl_prob), (f"FL+DP σ={DP_SIGMA}", y_test, dp_prob)],
        "ROC — FL vs FL+DP", OUT / "roc.png",
    )
    plot_metric_bars(df[["accuracy", "precision", "recall", "f1", "auc"]],
                     f"FL vs FL+DP (σ={DP_SIGMA})", OUT / "bar_metrics.png")

    plot_training_curves(
        {"FL (no DP)": fl_hist, f"FL+DP σ={DP_SIGMA}": dp_hist},
        metric="loss",
        title="Training Loss per Round",
        out_path=OUT / "training_loss.png",
    )
    plot_training_curves(
        {"FL (no DP)": fl_hist, f"FL+DP σ={DP_SIGMA}": dp_hist},
        metric="binary_accuracy",
        title="Training Accuracy per Round",
        out_path=OUT / "training_accuracy.png",
    )

    pd.DataFrame(fl_hist).to_csv(OUT / "fl_history.csv", index=False)
    pd.DataFrame(dp_hist).to_csv(OUT / "fl_dp_history.csv", index=False)
    print(f"\nArtifacts saved in {OUT}")


if __name__ == "__main__":
    main()
