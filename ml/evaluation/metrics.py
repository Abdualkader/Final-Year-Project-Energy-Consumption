"""
EnerVision — ML Evaluation Metrics Module
Module: ml.evaluation.metrics

Calculates regression performance metrics (MAE, RMSE, R², MAPE, Bias)
and compiles comparative evaluation benchmarks across models and baselines.
"""

from typing import Dict, Any, Union
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def calculate_metrics(
    y_true: Union[pd.Series, np.ndarray, list],
    y_pred: Union[pd.Series, np.ndarray, list]
) -> Dict[str, float]:
    """
    Computes regression evaluation metrics.

    Args:
        y_true: Ground truth consumption values in kWh.
        y_pred: Predicted consumption values in kWh.

    Returns:
        Dict of formatted metric floats.
    """
    yt = np.asarray(y_true, dtype=float)
    yp = np.asarray(y_pred, dtype=float)

    if len(yt) != len(yp):
        raise ValueError(f"Length mismatch: y_true has {len(yt)}, y_pred has {len(yp)}.")

    if len(yt) == 0:
        raise ValueError("Cannot calculate metrics on empty arrays.")

    mae = float(mean_absolute_error(yt, yp))
    rmse = float(np.sqrt(mean_squared_error(yt, yp)))

    # Handle R² with care for small sample sizes or zero variance
    var_yt = np.var(yt)
    if var_yt == 0:
        r2 = 0.0
    else:
        r2 = float(r2_score(yt, yp))

    # MAPE: avoid division by zero
    non_zero_mask = yt != 0
    if np.any(non_zero_mask):
        mape = float(np.mean(np.abs((yt[non_zero_mask] - yp[non_zero_mask]) / yt[non_zero_mask])) * 100.0)
    else:
        mape = 0.0

    residuals = yt - yp
    mean_bias = float(np.mean(residuals))
    max_error = float(np.max(np.abs(residuals)))

    return {
        'mae_kwh': round(mae, 2),
        'rmse_kwh': round(rmse, 2),
        'r2_score': round(r2, 4),
        'mape_pct': round(mape, 2),
        'mean_bias_kwh': round(mean_bias, 2),
        'max_error_kwh': round(max_error, 2),
        'sample_count': int(len(yt))
    }


def compare_models(
    model_predictions: Dict[str, np.ndarray],
    y_true: Union[pd.Series, np.ndarray]
) -> pd.DataFrame:
    """
    Constructs a comparative DataFrame evaluating multiple models on the same validation target.

    Args:
        model_predictions: Dict mapping model_name -> prediction array.
        y_true: Ground truth target vector.

    Returns:
        pd.DataFrame: Tabular performance summary sorted by MAE.
    """
    rows = []
    for name, y_pred in model_predictions.items():
        metrics = calculate_metrics(y_true, y_pred)
        rows.append({
            'Model': name,
            'MAE (kWh)': metrics['mae_kwh'],
            'RMSE (kWh)': metrics['rmse_kwh'],
            'R² Score': metrics['r2_score'],
            'MAPE (%)': metrics['mape_pct'],
            'Mean Bias (kWh)': metrics['mean_bias_kwh'],
            'Max Error (kWh)': metrics['max_error_kwh'],
            'Sample Size': metrics['sample_count']
        })

    df_comp = pd.DataFrame(rows).sort_values(by='MAE (kWh)').reset_index(drop=True)
    return df_comp
