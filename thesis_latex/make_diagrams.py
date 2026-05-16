"""Generate additional schematic diagrams for the LaTeX thesis.

Outputs saved into figures/:
    * preprocessing_pipeline.png  --- data preprocessing flow
    * fedavg_flow.png             --- Federated Averaging algorithm flow
    * dp_mechanism.png            --- client clipping + Gaussian noise + aggregation
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrow, FancyBboxPatch

FIG = Path(__file__).resolve().parent / "figures"
FIG.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------------------------------
# Preprocessing pipeline flowchart
# --------------------------------------------------------------------------

def preprocessing_pipeline():
    fig, ax = plt.subplots(figsize=(10, 3.2))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 3)
    ax.axis("off")

    stages = [
        ("Raw CSV\n421,343 rows",    "#E8F1FB", "#1F3A68"),
        ("Drop NaN +\nEncode Target", "#D6E5F5", "#1F3A68"),
        ("One-Hot\nCategoricals",     "#C4D8EE", "#1F3A68"),
        ("Train / Test\nStratified 80/20", "#B2CBE8", "#1F3A68"),
        ("Standard\nScaler",          "#A0BFE2", "#1F3A68"),
        ("SMOTE on\nTrain Only",      "#8EB3DC", "#1F3A68"),
    ]
    x = 0.3
    width = 1.7
    gap = 0.25
    for label, fill, edge in stages:
        box = FancyBboxPatch((x, 1.0), width, 1.2,
                             boxstyle="round,pad=0.08",
                             fc=fill, ec=edge, lw=1.4)
        ax.add_patch(box)
        ax.text(x + width / 2, 1.6, label,
                ha="center", va="center",
                fontsize=10, fontweight="bold", color=edge)
        x += width + gap
        if x < 11:
            ax.annotate("", xy=(x, 1.6), xytext=(x - gap, 1.6),
                        arrowprops=dict(arrowstyle="->", color=edge, lw=1.6))

    ax.text(6, 2.7, "Data Preprocessing Pipeline",
            ha="center", fontsize=13, fontweight="bold", color="#1F3A68")
    fig.tight_layout()
    fig.savefig(FIG / "preprocessing_pipeline.png", dpi=150,
                bbox_inches="tight")
    plt.close(fig)


# --------------------------------------------------------------------------
# FedAvg round flowchart
# --------------------------------------------------------------------------

def fedavg_flow():
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")

    def box(x, y, w, h, text, fill, edge="#1F3A68"):
        b = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08",
                           fc=fill, ec=edge, lw=1.4)
        ax.add_patch(b)
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
                fontsize=10, fontweight="bold", color=edge)

    # Top block: server broadcast
    box(2.5, 8.2, 5.0, 1.2, "Server broadcasts $\\theta^{r-1}$", "#E8F1FB")
    # Middle row: 5 clients
    xs = [0.3, 2.1, 3.9, 5.7, 7.5]
    for i, x in enumerate(xs, 1):
        box(x, 5.8, 1.7, 1.3,
            f"Client {i}\nLocal SGD on\n$\\mathcal{{D}}_{i}$", "#D6E5F5")
    # Arrow broadcast to each client
    for x in xs:
        ax.annotate("", xy=(x + 0.85, 7.1), xytext=(5.0, 8.2),
                    arrowprops=dict(arrowstyle="->", color="#1F3A68", lw=1.0))
    # Deltas from clients
    for x in xs:
        ax.annotate("", xy=(5.0, 4.1), xytext=(x + 0.85, 5.8),
                    arrowprops=dict(arrowstyle="->", color="tab:red", lw=1.0))
    # Aggregation block
    box(2.5, 2.9, 5.0, 1.2,
        "Server aggregates: $\\theta^r = \\theta^{r-1} + \\frac{1}{N}\\sum_k \\delta_k$",
        "#B2CBE8")
    # Back to top (loop)
    ax.annotate("", xy=(1.5, 8.8), xytext=(1.5, 3.5),
                arrowprops=dict(arrowstyle="->", color="tab:green",
                                lw=1.4, connectionstyle="arc3,rad=-0.4"))
    ax.text(0.5, 6.1, "Next round",
            rotation=90, ha="center", va="center",
            fontsize=10, color="tab:green", fontweight="bold")
    # Title
    ax.text(5.0, 9.7, "Federated Averaging --- One Communication Round",
            ha="center", fontsize=12, fontweight="bold", color="#1F3A68")
    # Exit after R rounds
    box(3.8, 0.6, 2.4, 1.0, "After $R$ rounds\nreturn $\\theta^R$", "#A0BFE2")
    ax.annotate("", xy=(5.0, 1.7), xytext=(5.0, 2.9),
                arrowprops=dict(arrowstyle="->", color="#1F3A68", lw=1.0))

    fig.tight_layout()
    fig.savefig(FIG / "fedavg_flow.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


# --------------------------------------------------------------------------
# DP mechanism: clipping + Gaussian noise on server
# --------------------------------------------------------------------------

def dp_mechanism():
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis("off")

    def box(x, y, w, h, text, fill, edge="#1F3A68", size=10):
        b = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08",
                           fc=fill, ec=edge, lw=1.4)
        ax.add_patch(b)
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
                fontsize=size, fontweight="bold", color=edge)

    # Client updates on the left
    for i, y in enumerate([4.3, 3.1, 1.9, 0.7]):
        box(0.3, y, 1.8, 0.9, f"Client {i + 1}\n$\\delta_{i + 1}$", "#D6E5F5")
    ax.text(1.2, 5.4, "Client updates",
            ha="center", fontsize=10, fontweight="bold", color="#1F3A68")

    # Clipping step
    box(2.8, 2.4, 2.0, 1.3, "Clip to\n$\\|\\delta_k\\|_2 \\leq C$", "#B2CBE8")
    for y in [4.75, 3.55, 2.35, 1.15]:
        ax.annotate("", xy=(2.8, 3.05), xytext=(2.1, y),
                    arrowprops=dict(arrowstyle="->",
                                    color="#1F3A68", lw=1.0))

    # Average + Gaussian noise
    box(5.5, 2.4, 2.2, 1.3,
        "Average +\n$\\mathcal{N}(0,(\\sigma C)^2)$", "#8EB3DC")
    ax.annotate("", xy=(5.5, 3.05), xytext=(4.8, 3.05),
                arrowprops=dict(arrowstyle="->", color="#1F3A68", lw=1.0))

    # Global update
    box(8.5, 2.4, 2.8, 1.3,
        "Update $\\theta^r$ and\ncompose R\\'enyi $\\varepsilon$", "#70A6D6")
    ax.annotate("", xy=(8.5, 3.05), xytext=(7.7, 3.05),
                arrowprops=dict(arrowstyle="->", color="#1F3A68", lw=1.0))

    # Title
    ax.text(6, 5.5, "Server-Side Gaussian Differential Privacy Mechanism",
            ha="center", fontsize=12, fontweight="bold", color="#1F3A68")

    # Legend for noise
    ax.text(6.6, 1.2,
            "$\\sigma$ = noise multiplier   $C$ = clipping norm   "
            "$\\delta = 10^{-5}$",
            ha="center", fontsize=9, style="italic")

    fig.tight_layout()
    fig.savefig(FIG / "dp_mechanism.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    preprocessing_pipeline()
    fedavg_flow()
    dp_mechanism()
    print("All diagrams saved under", FIG)
