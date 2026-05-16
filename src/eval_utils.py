"""Metric computation + plotting helpers shared by all three experiments."""
from __future__ import annotations

from pathlib import Path
from typing import Dict, Iterable, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)


def binary_metrics(y_true: np.ndarray, y_prob: np.ndarray, threshold: float = 0.5) -> Dict[str, float]:
    y_pred = (y_prob >= threshold).astype(int)
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, zero_division=0),
        "recall": recall_score(y_true, y_pred, zero_division=0),
        "f1": f1_score(y_true, y_pred, zero_division=0),
        "auc": roc_auc_score(y_true, y_prob),
    }


def plot_confusion(y_true, y_pred, title: str, out_path: Path):
    cm = confusion_matrix(y_true, y_pred)
    fig, ax = plt.subplots(figsize=(4.5, 4))
    sns.heatmap(
        cm, annot=True, fmt="d", cmap="Blues", cbar=False,
        xticklabels=["No HA", "HA"], yticklabels=["No HA", "HA"], ax=ax,
    )
    ax.set_xlabel("Predicted")
    ax.set_ylabel("True")
    ax.set_title(title)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_roc_multi(curves: List[Tuple[str, np.ndarray, np.ndarray]], title: str, out_path: Path):
    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    for name, y_true, y_prob in curves:
        fpr, tpr, _ = roc_curve(y_true, y_prob)
        auc = roc_auc_score(y_true, y_prob)
        ax.plot(fpr, tpr, label=f"{name} (AUC={auc:.3f})")
    ax.plot([0, 1], [0, 1], "k--", alpha=0.4)
    ax.set_xlabel("False Positive Rate")
    ax.set_ylabel("True Positive Rate")
    ax.set_title(title)
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_metric_bars(df: pd.DataFrame, title: str, out_path: Path):
    """df: rows=models, cols=metrics."""
    ax = df.plot(kind="bar", figsize=(8, 4.5), rot=0, width=0.78, edgecolor="black")
    ax.set_title(title)
    ax.set_ylabel("Score")
    ax.set_ylim(0, 1.05)
    ax.legend(loc="lower right", ncol=len(df.columns))
    for container in ax.containers:
        ax.bar_label(container, fmt="%.3f", fontsize=7, padding=2)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def plot_training_curves(histories: Dict[str, List[dict]], metric: str, title: str, out_path: Path):
    fig, ax = plt.subplots(figsize=(6.5, 4))
    for name, hist in histories.items():
        xs = [h["round"] for h in hist]
        ys = [h[metric] for h in hist]
        ax.plot(xs, ys, marker="o", markersize=3, label=name)
    ax.set_xlabel("FL Round")
    ax.set_ylabel(metric)
    ax.set_title(title)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def save_metrics_csv(metrics: Dict[str, Dict[str, float]], out_path: Path) -> pd.DataFrame:
    df = pd.DataFrame(metrics).T
    df.to_csv(out_path)
    return df
