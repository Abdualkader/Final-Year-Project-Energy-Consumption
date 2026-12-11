"""
EnerVision — Week 10 Evaluation & Residual Visualization Module
Module: ml.evaluation.visualize_week10

Generates publication-quality charts for model comparison and residual diagnostics:
1. week_10_model_comparison.png: Comprehensive benchmark comparing MAE, RMSE, and MAPE.
2. week_10_residuals_vs_fitted.png: Residuals vs. Fitted values for heteroscedasticity analysis.
3. week_10_residual_distribution.png: Error distribution comparison across top estimators.
4. week_10_walk_forward_vs_holdout.png: Trajectory comparison of Fixed Holdout vs Walk-Forward.
"""

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from sklearn.linear_model import LinearRegression
import joblib

from ml.data.loader import EnergyDataLoader
from ml.preprocessing.features import FeatureEngineeringPipeline, DEFAULT_FEATURE_NAMES
from ml.evaluation.comparison import ModelComparisonEngine

logger = logging = __import__('logging').getLogger(__name__)


def generate_week_10_figures(figures_dir: str = None) -> None:
    """
    Renders all Week 10 model comparison and residual analysis charts.
    """
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    if figures_dir is None:
        figures_dir = os.path.join(base_dir, 'ml', 'evaluation', 'figures')

    os.makedirs(figures_dir, exist_ok=True)

    engine = ModelComparisonEngine()
    holdout_df, predictions, models = engine.run_fixed_holdout_comparison()
    wf_df = engine.run_walk_forward_validation()

    val_df = engine.val_df
    y_val = engine.y_val.values
    dates = pd.to_datetime(val_df['date'])
    month_labels = [d.strftime('%b') for d in dates]

    cand_preds = predictions['Linear Regression (Harmonic)']
    cand_residuals = y_val - cand_preds

    plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
    plt.rcParams['font.sans-serif'] = 'Arial', 'DejaVu Sans', 'Helvetica'

    # -------------------------------------------------------------
    # Figure 1: Comprehensive Model Comparison Bar Chart
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(12, 6), dpi=300)

    # Filter out overfit baseline for readability or display top models
    plot_df = holdout_df[holdout_df['Model'] != 'Historical Mean Baseline'].copy()
    model_names = [m.replace(' (Harmonic)', '').replace('Baseline', '').strip() for m in plot_df['Model']]

    x = np.arange(len(model_names))
    width = 0.35

    rects1 = ax.bar(x - width/2, plot_df['MAE (kWh)'], width, label='MAE (kWh)', color='#0284c7', alpha=0.9)
    rects2 = ax.bar(x + width/2, plot_df['RMSE (kWh)'], width, label='RMSE (kWh)', color='#0f766e', alpha=0.9)

    for rect in rects1:
        h = rect.get_height()
        ax.annotate(f'{h:,.0f}', xy=(rect.get_x() + rect.get_width() / 2, h),
                    xytext=(0, 4), textcoords="offset points", ha='center', va='bottom',
                    fontsize=8, fontweight='bold', color='#1e293b')

    for rect in rects2:
        h = rect.get_height()
        ax.annotate(f'{h:,.0f}', xy=(rect.get_x() + rect.get_width() / 2, h),
                    xytext=(0, 4), textcoords="offset points", ha='center', va='bottom',
                    fontsize=8, fontweight='bold', color='#0f766e')

    ax.set_title('EnerVision: Multi-Model Validation Benchmark (2017 Unseen Holdout)\nBuilding: Hog_office_Betsy',
                 fontsize=12, fontweight='bold', pad=12)
    ax.set_ylabel('Error in kWh', fontsize=10, labelpad=8)
    ax.set_xticks(x)
    ax.set_xticklabels(model_names, rotation=20, ha='right', fontsize=9)
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda val, pos: f'{val:,.0f}'))
    ax.legend(loc='upper left', frameon=True, fontsize=9.5)

    plt.tight_layout()
    fig1_path = os.path.join(figures_dir, 'week_10_model_comparison.png')
    fig.savefig(fig1_path, dpi=300)
    plt.close(fig)

    # -------------------------------------------------------------
    # Figure 2: Residuals vs. Fitted Values (Heteroscedasticity Analysis)
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(9, 5), dpi=300)

    ax.axhline(0, color='#64748b', linestyle='--', linewidth=1.2)
    scatter = ax.scatter(
        cand_preds, cand_residuals,
        s=80, c=dates.dt.month, cmap='viridis', edgecolors='#1e293b', alpha=0.85, zorder=3
    )
    cbar = plt.colorbar(scatter, ax=ax)
    cbar.set_label('Calendar Month (1=Jan .. 12=Dec)', fontsize=9)

    # Annotate points with month names
    for i, (f, r, m_str) in enumerate(zip(cand_preds, cand_residuals, month_labels)):
        ax.annotate(
            m_str, (f, r),
            xytext=(6, 4), textcoords='offset points', fontsize=8.5, color='#334155'
        )

    ax.set_title('EnerVision: Candidate Model Residuals vs. Fitted Values (2017)\nHeteroscedasticity & Linearity Audit',
                 fontsize=12, fontweight='bold', pad=12)
    ax.set_xlabel('Fitted Predicted Consumption (kWh)', fontsize=10, labelpad=8)
    ax.set_ylabel('Residual Error: $y - \\hat{y}$ (kWh)', fontsize=10, labelpad=8)
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda val, pos: f'{val:,.0f}'))
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda val, pos: f'{val:,.0f}'))

    # Shaded band representing mean bias
    mean_bias = np.mean(cand_residuals)
    ax.axhline(mean_bias, color='#dc2626', linestyle=':', linewidth=1.4, label=f'Mean Bias: {mean_bias:,.0f} kWh')
    ax.legend(loc='upper right', frameon=True, fontsize=9)

    plt.tight_layout()
    fig2_path = os.path.join(figures_dir, 'week_10_residuals_vs_fitted.png')
    fig.savefig(fig2_path, dpi=300)
    plt.close(fig)

    # -------------------------------------------------------------
    # Figure 3: Residual Distribution Across Candidate vs Alternatives
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(9, 5), dpi=300)

    rf_res = y_val - predictions['Random Forest (n=50, depth=2)']
    ridge_res = y_val - predictions['Ridge Regression (alpha=1.0)']

    bins = np.linspace(-180000, 100000, 8)
    ax.hist(cand_residuals, bins=bins, alpha=0.6, label='Linear Regression (Harmonic)', color='#0284c7', edgecolor='white')
    ax.hist(ridge_res, bins=bins, alpha=0.5, label='Ridge Regression (alpha=1.0)', color='#d97706', edgecolor='white')
    ax.hist(rf_res, bins=bins, alpha=0.4, label='Random Forest (depth=2)', color='#10b981', edgecolor='white')

    ax.axvline(0, color='#64748b', linestyle='--', linewidth=1.2, label='Zero Error Baseline')
    ax.axvline(mean_bias, color='#dc2626', linestyle=':', linewidth=1.4, label=f'Mean Bias ({mean_bias:,.0f} kWh)')

    ax.set_title('EnerVision: Residual Error Distribution Comparison (2017 Validation)', fontsize=12, fontweight='bold', pad=12)
    ax.set_xlabel('Residual Error (kWh)', fontsize=10, labelpad=8)
    ax.set_ylabel('Frequency (Months)', fontsize=10, labelpad=8)
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda val, pos: f'{val:,.0f}'))
    ax.legend(loc='upper left', frameon=True, fontsize=9)

    plt.tight_layout()
    fig3_path = os.path.join(figures_dir, 'week_10_residual_distribution.png')
    fig.savefig(fig3_path, dpi=300)
    plt.close(fig)

    # -------------------------------------------------------------
    # Figure 4: Walk-Forward Expanding Window vs Fixed Holdout
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(11, 5), dpi=300)

    # Reconstruct walk forward predictions
    wf_cand_preds = []
    X_full_h, y_full = engine.pipe_harmonic.transform(engine.full_df)
    for t in range(12, 24):
        X_tr = X_full_h.iloc[:t]
        y_tr = y_full.iloc[:t]
        lr_wf = LinearRegression().fit(X_tr, y_tr)
        wf_cand_preds.append(lr_wf.predict(X_full_h.iloc[t:t+1])[0])

    ax.plot(dates, y_val, marker='o', markersize=6, color='#1e293b', linewidth=2.2, label='Actual 2017 Consumption (kWh)')
    ax.plot(dates, cand_preds, marker='s', markersize=5, color='#0284c7', linewidth=1.8, linestyle='--', label='Fixed Holdout (Trained on 2016 only)')
    ax.plot(dates, wf_cand_preds, marker='^', markersize=5, color='#10b981', linewidth=1.8, linestyle=':', label='Walk-Forward (Expanding Monthly Window)')

    ax.set_title('EnerVision: Validation Trajectory — Fixed Holdout vs. Walk-Forward Expanding Window\nCandidate Model: Linear Regression (Harmonic)',
                 fontsize=12, fontweight='bold', pad=12)
    ax.set_xlabel('Month (2017)', fontsize=10, labelpad=8)
    ax.set_ylabel('Electricity Consumption (kWh)', fontsize=10, labelpad=8)
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda val, pos: f'{val:,.0f}'))
    plt.xticks(dates, month_labels, fontsize=9.5)
    ax.legend(loc='upper right', frameon=True, facecolor='white', fontsize=9.5)

    plt.tight_layout()
    fig4_path = os.path.join(figures_dir, 'week_10_walk_forward_vs_holdout.png')
    fig.savefig(fig4_path, dpi=300)
    plt.close(fig)

    print("Week 10 figures successfully rendered:")
    print(f"1. {fig1_path}")
    print(f"2. {fig2_path}")
    print(f"3. {fig3_path}")
    print(f"4. {fig4_path}")


if __name__ == '__main__':
    generate_week_10_figures()
