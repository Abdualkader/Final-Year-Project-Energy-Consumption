"""
EnerVision — Baseline Prediction Models
Module: ml.training.baseline

Provides heuristic reference models against which machine-learning improvements are benchmarked:
1. HistoricalMeanBaseline: Predicts constant historical training average.
2. SeasonalNaiveBaseline: Predicts same calendar month from prior year (t - 12).
3. NaiveLag1Baseline: Predicts previous month's consumption (t - 1).
"""

from typing import Union, Dict, Any
import numpy as np
import pandas as pd


class HistoricalMeanBaseline:
    """
    Predicts constant arithmetic mean of training consumption.
    Benchmark reference representing minimal statistical insight.
    """

    def __init__(self):
        self.mean_value: float = 0.0
        self.is_fitted: bool = False

    def fit(self, X: pd.DataFrame, y: Union[pd.Series, np.ndarray]) -> "HistoricalMeanBaseline":
        y_arr = np.asarray(y, dtype=float)
        self.mean_value = float(np.mean(y_arr))
        self.is_fitted = True
        return self

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        if not self.is_fitted:
            raise RuntimeError("Model is not fitted yet.")
        n_samples = len(X)
        return np.full(shape=(n_samples,), fill_value=self.mean_value, dtype=float)


class SeasonalNaiveBaseline:
    """
    Predicts consumption for month m in year Y using observed consumption of month m in year Y-1.
    Very strong domain benchmark for commercial building cooling/heating seasonality.
    """

    def __init__(self):
        self.monthly_lookup: Dict[int, float] = {}
        self.fallback_mean: float = 0.0
        self.is_fitted: bool = False

    def fit(self, X: pd.DataFrame, y: Union[pd.Series, np.ndarray]) -> "SeasonalNaiveBaseline":
        if 'month' not in X.columns:
            raise KeyError("SeasonalNaiveBaseline requires 'month' column in feature matrix X.")

        y_arr = np.asarray(y, dtype=float)
        self.fallback_mean = float(np.mean(y_arr))

        # Build map of month -> most recent observed consumption
        months = X['month'].astype(int).values
        for m, val in zip(months, y_arr):
            self.monthly_lookup[m] = float(val)

        self.is_fitted = True
        return self

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        if not self.is_fitted:
            raise RuntimeError("Model is not fitted yet.")
        if 'month' not in X.columns:
            raise KeyError("SeasonalNaiveBaseline requires 'month' column in feature matrix X.")

        months = X['month'].astype(int).values
        preds = np.array([self.monthly_lookup.get(m, self.fallback_mean) for m in months], dtype=float)
        return preds


class NaiveLag1Baseline:
    """
    Predicts consumption for time t using consumption at time t-1.
    """

    def __init__(self):
        self.last_observed: float = 0.0
        self.is_fitted: bool = False

    def fit(self, X: pd.DataFrame, y: Union[pd.Series, np.ndarray]) -> "NaiveLag1Baseline":
        y_arr = np.asarray(y, dtype=float)
        self.last_observed = float(y_arr[-1])
        self.is_fitted = True
        return self

    def predict(self, X: pd.DataFrame, previous_actuals: Union[pd.Series, np.ndarray] = None) -> np.ndarray:
        if not self.is_fitted:
            raise RuntimeError("Model is not fitted yet.")

        if previous_actuals is not None:
            prev = np.asarray(previous_actuals, dtype=float)
            return prev

        # Otherwise constant last observed
        return np.full(shape=(len(X),), fill_value=self.last_observed, dtype=float)
