"""
EnerVision — ML Evaluation Visualization Module
Module: ml.evaluation.visualize

Generates publication-quality evaluation figures from genuine model outputs:
1. actual_vs_predicted.png: Chronological trajectory across 2016 training and 2017 validation.
2. residuals_analysis.png: Residual error time series and distribution on unseen validation data.
3. baseline_comparison.png: Side-by-side benchmark comparison against heuristic baselines.
"""

import os
import sys
import logging
from typing import Optional
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Headless backend
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

from ml.data.loader import EnergyDataLoader
from ml.preprocessing.features import FeatureEngineeringPipeline, DEFAULT_FEATURE_NAMES
from ml.training.baseline import HistoricalMeanBaseline, SeasonalNaiveBaseline
from ml.evaluation.metrics import calculate_metrics, compare_models
import joblib

logger = logging.getLogger(__name__)


def generate_evaluation_figures(
    figures_dir: Optional[str] = None,
    eval_dir: Optional[str] = None
) -> None:
    """
    Renders and saves all evaluation charts using verified model artifacts and real BDG2 data.
    """
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    if figures_dir is None:
        figures_dir = os.path.join(base_dir, 'ml', 'evaluation', 'figures')
    if eval_dir is None:
        eval_dir = os.path.join(base_dir, 'ml', 'evaluation')

    os.makedirs(figures_dir, exist_ok=True)

    # 1. Load Data & Models
    loader = EnergyDataLoader()
    train_df, val_df = loader.get_train_val_split('2017-01-01')
    full_df = loader.load_data()

    pipeline = FeatureEngineeringPipeline(feature_names=DEFAULT_FEATURE_NAMES)
    X_train, y_train = pipeline.transform(train_df)
    X_val, y_val = pipeline.transform(val_df)
    X_full, y_full = pipeline.transform(full_df)

    models_dir = os.path.join(base_dir, 'ml', 'models')
    model_path = os.path.join(models_dir, 'linear_regression_v1.joblib')

    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Trained model not found at: {model_path}. Please run train.py first.")

    lr_model = joblib.load(model_path)

    # Predictions
    lr_train_preds = lr_model.predict(X_train)
    lr_val_preds = lr_model.predict(X_val)
    lr_full_preds = lr_model.predict(X_full)

    val_metrics = calculate_metrics(y_val, lr_val_preds)

    # Baseline predictions on validation set
    mean_baseline = HistoricalMeanBaseline()
    mean_baseline.fit(train_df, y_train)
    mean_val_preds = mean_baseline.predict(val_df)

    season_baseline = SeasonalNaiveBaseline()
    season_baseline.fit(train_df[['month']], y_train)
    season_val_preds = season_baseline.predict(val_df[['month']])

    # Set aesthetic style
    plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
    plt.rcParams['font.sans-serif'] = 'Arial', 'DejaVu Sans', 'Helvetica'
    plt.rcParams['axes.edgecolor'] = '#cbd5e1'
    plt.rcParams['axes.linewidth'] = 0.8

    # -------------------------------------------------------------
    # Figure 1: Actual vs Predicted Consumption (2016-2017)
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(12, 6), dpi=300)

    dates = pd.to_datetime(full_df['date'])
    split_idx = len(train_df)

    # Background shading for Train vs Validation periods
    ax.axvspan(dates.iloc[0], dates.iloc[split_idx - 1], color='#f1f5f9', alpha=0.7, label='Training Period (2016)')
    ax.axvspan(dates.iloc[split_idx], dates.iloc[-1], color='#ecfdf5', alpha=0.7, label='Validation Period (2017 — Unseen)')
    ax.axvline(dates.iloc[split_idx], color='#059669', linestyle='--', linewidth=1.5, alpha=0.8)

    # Plot actuals
    ax.plot(
        dates, y_full,
        marker='o', markersize=6, color='#1e293b', linewidth=2.2,
        label='Actual Monthly Consumption (kWh)'
    )

    # Plot Linear Regression predictions
    ax.plot(
        dates, lr_full_preds,
        marker='s', markersize=5, color='#0284c7', linewidth=2.0, linestyle='-',
        label='Linear Regression Prediction (kWh)'
    )

    # Plot Seasonal Naive for validation
    ax.plot(
        dates.iloc[split_idx:], season_val_preds,
        marker='^', markersize=5, color='#d97706', linewidth=1.5, linestyle=':',
        label='Seasonal Naive Baseline (t-12)'
    )

    # Formatting
    ax.set_title(
        'EnerVision: Monthly Electricity Consumption — Actual vs. Predicted (2016–2017)\n'
        'Building: Hog_office_Betsy | Primary Meter: Electricity',
        fontsize=13, fontweight='bold', pad=14, color='#0f172a'
    )
    ax.set_xlabel('Month / Year', fontsize=11, labelpad=8, color='#334155')
    ax.set_ylabel('Electricity Consumption (kWh)', fontsize=11, labelpad=8, color='#334155')
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f'{x:,.0f}'))

    # Metrics annotation box
    metrics_text = (
        f"Validation Set (2017) Performance:\n"
        f"• MAE:  {val_metrics['mae_kwh']:,.0f} kWh\n"
        f"• RMSE: {val_metrics['rmse_kwh']:,.0f} kWh\n"
        f"• R²:   {val_metrics['r2_score']:.3f}\n"
        f"• MAPE: {val_metrics['mape_pct']:.1f}%"
    )
    ax.text(
        0.02, 0.95, metrics_text,
        transform=ax.transAxes, fontsize=9.5, verticalalignment='top',
        bbox=dict(boxstyle='round,pad=0.6', facecolor='white', edgecolor='#94a3b8', alpha=0.92)
    )

    ax.legend(loc='upper right', frameon=True, facecolor='white', edgecolor='#cbd5e1', fontsize=9.5)
    plt.xticks(dates, [d.strftime('%b %y') for d in dates], rotation=45, ha='right', fontsize=9)
    plt.tight_layout()

    fig1_path = os.path.join(figures_dir, 'actual_vs_predicted.png')
    fig.savefig(fig1_path, dpi=300)
    plt.close(fig)
    logger.info(f"Figure 1 saved to: {fig1_path}")

    # -------------------------------------------------------------
    # Figure 2: Residuals Analysis (Validation Period 2017)
    # -------------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5), dpi=300)

    val_dates = pd.to_datetime(val_df['date'])
    residuals = y_val.values - lr_val_preds

    # Subplot A: Residuals Time Series
    ax1.axhline(0, color='#64748b', linestyle='--', linewidth=1.2)
    bars = ax1.bar(
        [d.strftime('%b') for d in val_dates],
        residuals,
        color=['#ef4444' if r < 0 else '#3b82f6' for r in residuals],
        alpha=0.85, width=0.55, edgecolor='#475569'
    )
    ax1.set_title('Residuals by Month ($y_{actual} - \\hat{y}_{pred}$) — 2017', fontsize=11, fontweight='bold', color='#0f172a')
    ax1.set_xlabel('Validation Month (2017)', fontsize=10, labelpad=6)
    ax1.set_ylabel('Residual Error (kWh)', fontsize=10, labelpad=6)
    ax1.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f'{x:,.0f}'))

    # Subplot B: Residual Histogram
    ax2.hist(residuals, bins=6, color='#6366f1', edgecolor='white', alpha=0.85, density=False)
    ax2.axvline(np.mean(residuals), color='#dc2626', linestyle='--', linewidth=1.5,
                label=f'Mean Bias: {np.mean(residuals):,.0f} kWh')
    ax2.set_title('Residual Error Distribution (2017)', fontsize=11, fontweight='bold', color='#0f172a')
    ax2.set_xlabel('Residual Error (kWh)', fontsize=10, labelpad=6)
    ax2.set_ylabel('Frequency (Months)', fontsize=10, labelpad=6)
    ax2.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f'{x:,.0f}'))
    ax2.legend(loc='upper right', frameon=True, fontsize=9)

    plt.suptitle('EnerVision: Residual Error Diagnostics on Unseen Validation Data (2017)', fontsize=12, fontweight='bold', y=0.98)
    plt.tight_layout()

    fig2_path = os.path.join(figures_dir, 'residuals_analysis.png')
    fig.savefig(fig2_path, dpi=300)
    plt.close(fig)
    logger.info(f"Figure 2 saved to: {fig2_path}")

    # -------------------------------------------------------------
    # Figure 3: Benchmark Comparison Bar Chart
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(10, 5), dpi=300)

    # Models to compare
    model_labels = [
        'Linear Regression\n(Harmonic)',
        'Seasonal Naive\n(t - 12)',
        'Historical Mean\nBaseline'
    ]
    mae_values = [
        val_metrics['mae_kwh'],
        calculate_metrics(y_val, season_val_preds)['mae_kwh'],
        calculate_metrics(y_val, mean_val_preds)['mae_kwh']
    ]
    rmse_values = [
        val_metrics['rmse_kwh'],
        calculate_metrics(y_val, season_val_preds)['rmse_kwh'],
        calculate_metrics(y_val, mean_val_preds)['rmse_kwh']
    ]

    x = np.arange(len(model_labels))
    width = 0.35

    rects1 = ax.bar(x - width/2, mae_values, width, label='MAE (kWh)', color='#0284c7', alpha=0.9)
    rects2 = ax.bar(x + width/2, rmse_values, width, label='RMSE (kWh)', color='#0f766e', alpha=0.9)

    # Add numeric labels above bars
    def autolabel(rects):
        for rect in rects:
            height = rect.get_height()
            ax.annotate(
                f'{height:,.0f}',
                xy=(rect.get_x() + rect.get_width() / 2, height),
                xytext=(0, 4), textcoords="offset points",
                ha='center', va='bottom', fontsize=8.5, fontweight='bold', color='#1e293b'
            )

    autolabel(rects1)
    autolabel(rects2)

    ax.set_title('EnerVision: Model vs. Baseline Error Benchmark on 2017 Validation Set', fontsize=12, fontweight='bold', pad=12)
    ax.set_ylabel('Error (kWh)', fontsize=10, labelpad=8)
    ax.set_xticks(x)
    ax.set_xticklabels(model_labels, fontsize=9.5)
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f'{x:,.0f}'))
    ax.legend(loc='upper left', frameon=True, fontsize=9.5)

    plt.tight_layout()

    fig3_path = os.path.join(figures_dir, 'baseline_comparison.png')
    fig.savefig(fig3_path, dpi=300)
    plt.close(fig)
    logger.info(f"Figure 3 saved to: {fig3_path}")


if __name__ == '__main__':
    generate_evaluation_figures()
