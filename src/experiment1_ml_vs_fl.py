"""Experiment 1 — Centralized ML (LogReg, RandomForest) vs Federated Learning (TFF).

All models are trained on the SAME SMOTE-balanced training partition, evaluated on the
same held-out test set. Outputs metric table, confusion matrices, ROC, and bar chart.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression

from data_utils import RESULTS_DIR, load_and_preprocess, split_iid_clients
from eval_utils import (
    binary_metrics,
    plot_confusion,
    plot_metric_bars,
    plot_roc_multi,
    save_metrics_csv,
)
from fl_core import run_federated

OUT = RESULTS_DIR / "exp1_ml_vs_fl"
OUT.mkdir(parents=True, exist_ok=True)


def main(n_rounds: int = 50, n_clients: int = 5):
    X_train, X_test, y_train, y_test, _ = load_and_preprocess()
    print(f"Train: {X_train.shape}  Test: {X_test.shape}  pos-rate(test)={y_test.mean():.4f}")

    metrics = {}
    roc_curves = []

    # --- Logistic Regression ---
    print("\n[1/3] Logistic Regression")
    lr = LogisticRegression(max_iter=1000, n_jobs=-1)
    lr.fit(X_train, y_train)
    lr_prob = lr.predict_proba(X_test)[:, 1]
    metrics["LogisticRegression"] = binary_metrics(y_test, lr_prob)
    plot_confusion(y_test, (lr_prob >= 0.5).astype(int),
                   "Logistic Regression — Confusion Matrix",
                   OUT / "cm_logreg.png")
    roc_curves.append(("LogReg", y_test, lr_prob))

    # --- Random Forest ---
    print("[2/3] Random Forest")
    rf = RandomForestClassifier(n_estimators=200, n_jobs=-1, random_state=42)
    rf.fit(X_train, y_train)
    rf_prob = rf.predict_proba(X_test)[:, 1]
    metrics["RandomForest"] = binary_metrics(y_test, rf_prob)
    plot_confusion(y_test, (rf_prob >= 0.5).astype(int),
                   "Random Forest — Confusion Matrix",
                   OUT / "cm_rf.png")
    roc_curves.append(("RandomForest", y_test, rf_prob))

    # --- Federated Learning (no DP) ---
    print(f"[3/3] Federated Learning — {n_clients} clients × {n_rounds} rounds")
    clients = split_iid_clients(X_train, y_train, n_clients=n_clients)
    fl_model, fl_hist = run_federated(
        clients, input_dim=X_train.shape[1], n_rounds=n_rounds, dp_noise_multiplier=None
    )
    fl_prob = fl_model.predict(X_test, verbose=0).ravel()
    metrics["FederatedLearning"] = binary_metrics(y_test, fl_prob)
    plot_confusion(y_test, (fl_prob >= 0.5).astype(int),
                   "Federated Learning — Confusion Matrix",
                   OUT / "cm_fl.png")
    roc_curves.append(("FL", y_test, fl_prob))

    # --- Save artifacts ---
    df = save_metrics_csv(metrics, OUT / "metrics.csv")
    print("\nMetric table:\n", df.round(4))

    plot_metric_bars(df[["accuracy", "precision", "recall", "f1", "auc"]],
                     "Centralized ML vs Federated Learning",
                     OUT / "bar_metrics.png")
    plot_roc_multi(roc_curves, "ROC — ML vs FL", OUT / "roc.png")

    # Save FL training history
    import pandas as pd
    pd.DataFrame(fl_hist).to_csv(OUT / "fl_history.csv", index=False)

    print(f"\nArtifacts saved in {OUT}")


if __name__ == "__main__":
    main()
