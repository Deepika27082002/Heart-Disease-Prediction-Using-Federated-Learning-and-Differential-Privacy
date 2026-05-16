# Thesis Experiments — Todo

## Goals
1. Compare centralized ML (LogReg, RandomForest) vs Federated Learning (5 clients, 50 rounds).
2. Compare FL with vs without Differential Privacy (Gaussian σ=0.5).
3. Sweep Gaussian noise σ ∈ {0.0, 0.1, 0.3, 0.5, 1.0, 2.0} — measure accuracy vs privacy (ε).

## Setup
- Conda env: `thesis-fl` (Python 3.10, TF 2.15.1 + CUDA 12.2 + cuDNN 8.9).
- GPU: NVIDIA RTX 2000 Ada (16 GB).
- TFF was abandoned — upstream pins yanked `jaxlib==0.4.14`. Replaced with custom FedAvg simulator in TF/Keras (same algorithm, identical math).

## Status — ALL DONE (GPU run, ~22 min wall-clock)

### Exp 1 — Centralized ML vs FL
| Model               | Accuracy | Precision | Recall | F1    | AUC   |
|---------------------|----------|-----------|--------|-------|-------|
| LogisticRegression  | 0.826    | 0.204     | 0.756  | 0.322 | 0.880 |
| RandomForest        | 0.948    | 0.556     | 0.237  | 0.332 | 0.874 |
| FederatedLearning   | 0.837    | 0.211     | 0.726  | 0.327 | 0.871 |

FL matches LogReg and approaches RF in AUC without centralizing data. RF has highest
raw accuracy but much lower recall — biased toward the majority class.

### Exp 2 — FL vs FL + DP (σ = 0.5)
| Model                | Accuracy | Precision | Recall | F1    | AUC   |
|----------------------|----------|-----------|--------|-------|-------|
| FL (no DP)           | 0.832    | 0.204     | 0.720  | 0.318 | 0.870 |
| FL + DP (σ=0.5)      | 0.580    | 0.073     | 0.575  | 0.130 | 0.600 |

DP at σ=0.5 degrades AUC from 0.87 → 0.60 — strong privacy has a real utility cost.

### Exp 3 — Noise sweep (ε at δ=1e-5, 50 rounds)
| σ   | ε           | Accuracy | F1    | AUC   |
|-----|-------------|----------|-------|-------|
| 0.0 | ∞           | 0.837    | 0.322 | 0.869 |
| 0.1 | 2861.8      | 0.814    | 0.304 | 0.866 |
| 0.3 | 388.2       | 0.575    | 0.171 | 0.765 |
| 0.5 | 166.0       | 0.541    | 0.061 | 0.356 |
| 1.0 | 57.3        | 0.577    | 0.095 | 0.489 |
| 2.0 | 22.0        | 0.404    | 0.082 | 0.438 |

Trend: as σ ↑ → ε ↓ (more privacy) but AUC collapses. σ∈[0.1, 0.3] is the usable
window; σ≥0.5 is effectively random.

## Artifacts (tasks/results/)
- exp1_ml_vs_fl/: metrics.csv, bar_metrics.png, roc.png, cm_{logreg,rf,fl}.png, fl_history.csv
- exp2_fl_vs_dp/: metrics.csv, bar_metrics.png, roc.png, cm_fl{,_dp}.png, training_{loss,accuracy}.png, fl_{,dp_}history.csv
- exp3_noise_sweep/: noise_sweep.csv, metrics.csv, privacy_utility_tradeoff.png, accuracy_vs_epsilon.png, metrics_per_sigma.png

## Review
- FL is viable on this dataset — AUC within 1 pp of centralized LogReg, with no data sharing.
- DP σ=0.5 too aggressive for a 5-client / 50-round regime; for thesis framing, σ≈0.1 gives a usable utility/privacy point (AUC 0.866, ε~2800 — high ε, but finite).
- ε values are large because there's no subsampling amplification (full participation each round); for tighter ε, sample clients per round.
