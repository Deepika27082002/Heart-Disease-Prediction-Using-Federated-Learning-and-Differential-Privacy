"""Shared data loading, preprocessing, and client-partitioning utilities."""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pandas as pd
from imblearn.over_sampling import SMOTE
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "heart_2022_no_nans (3).csv"
RESULTS_DIR = ROOT / "tasks" / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

TARGET = "HadHeartAttack"
SEED = 42


def load_and_preprocess(csv_path: os.PathLike = CSV_PATH, sample_frac: float | None = None):
    """Load, encode, standardize, split, and SMOTE-balance the heart-disease dataset.

    Returns (X_train, X_test, y_train, y_test, feature_names).
    y is {0, 1}. X is float32 numpy. Training set is SMOTE-oversampled; test is untouched.
    """
    df = pd.read_csv(csv_path)
    if sample_frac is not None and 0 < sample_frac < 1:
        df = df.sample(frac=sample_frac, random_state=SEED).reset_index(drop=True)

    # Map binary yes/no target
    df[TARGET] = df[TARGET].map({"Yes": 1, "No": 0}).astype(int)

    y = df[TARGET].values
    X = df.drop(columns=[TARGET])

    # One-hot encode categoricals; keep numerics as-is
    X = pd.get_dummies(X, drop_first=True)
    feature_names = X.columns.tolist()
    X = X.astype(np.float32).values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=SEED
    )

    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train).astype(np.float32)
    X_test = scaler.transform(X_test).astype(np.float32)

    sm = SMOTE(random_state=SEED)
    X_train, y_train = sm.fit_resample(X_train, y_train)
    X_train = X_train.astype(np.float32)
    y_train = y_train.astype(np.int32)
    y_test = y_test.astype(np.int32)

    return X_train, X_test, y_train, y_test, feature_names


def split_iid_clients(X: np.ndarray, y: np.ndarray, n_clients: int = 5, seed: int = SEED):
    """Shuffle and split training data into `n_clients` IID shards."""
    rng = np.random.default_rng(seed)
    idx = rng.permutation(len(X))
    shards = np.array_split(idx, n_clients)
    return [(X[s], y[s]) for s in shards]
