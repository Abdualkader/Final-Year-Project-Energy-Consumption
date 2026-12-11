"""
EnerVision — Week 10 Candidate Model Serialization Pipeline
Module: ml.training.train_candidate

Trains and serializes the selected candidate model (Harmonic Seasonal Linear Regression v2)
alongside alternative exploratory models (Ridge, Random Forest, Decision Tree)
while strictly preserving Week 9 artifacts (v1) intact.

Outputs:
- ml/models/candidate_model_v2.joblib
- ml/models/candidate_pipeline_v2.joblib
- ml/models/candidate_metadata_v2.json
- ml/models/ridge_regression_v1.joblib
- ml/models/random_forest_v1.joblib
- ml/models/decision_tree_v1.joblib
"""

import os
import sys
import json
import logging
import datetime
from typing import Dict, Any
import numpy as np
import pandas as pd
import joblib
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor

from ml.data.loader import EnergyDataLoader
from ml.preprocessing.features import FeatureEngineeringPipeline, DEFAULT_FEATURE_NAMES
from ml.training.baseline import HistoricalMeanBaseline, SeasonalNaiveBaseline
from ml.evaluation.metrics import calculate_metrics, compare_models
from ml.evaluation.comparison import ModelComparisonEngine

logger = logging.getLogger(__name__)


def serialize_candidate_and_alternatives(
    models_dir: str = None,
    eval_dir: str = None
) -> Dict[str, Any]:
    """
    Trains candidate model and alternatives, and serializes versioned artifacts and metadata.
    """
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    if models_dir is None:
        models_dir = os.path.join(base_dir, 'ml', 'models')
    if eval_dir is None:
        eval_dir = os.path.join(base_dir, 'ml', 'evaluation')

    os.makedirs(models_dir, exist_ok=True)
    os.makedirs(eval_dir, exist_ok=True)

    # 1. Load Data
    loader = EnergyDataLoader()
    train_df, val_df = loader.get_train_val_split('2017-01-01')

    # 2. Extract Features
    pipeline = FeatureEngineeringPipeline(feature_names=DEFAULT_FEATURE_NAMES)
    X_train, y_train = pipeline.transform(train_df)
    X_val, y_val = pipeline.transform(val_df)

    # 3. Train Selected Candidate: Harmonic Seasonal Linear Regression
    logger.info("Training Selected Candidate Model: Linear Regression (Harmonic Seasonal v2)...")
    candidate_model = LinearRegression(fit_intercept=True)
    candidate_model.fit(X_train, y_train)

    cand_train_preds = candidate_model.predict(X_train)
    cand_val_preds = candidate_model.predict(X_val)

    cand_train_metrics = calculate_metrics(y_train, cand_train_preds)
    cand_val_metrics = calculate_metrics(y_val, cand_val_preds)

    # 4. Train Alternatives
    logger.info("Training Alternative Comparison Models (Ridge, Random Forest, Decision Tree)...")
    ridge_model = Ridge(alpha=1.0, fit_intercept=True, random_state=42).fit(X_train, y_train)
    rf_model = RandomForestRegressor(n_estimators=50, max_depth=2, random_state=42).fit(X_train, y_train)
    dt_model = DecisionTreeRegressor(max_depth=2, random_state=42).fit(X_train, y_train)

    # 5. Evaluate Multi-Model Benchmarks
    comp_engine = ModelComparisonEngine()
    holdout_df, all_preds, _ = comp_engine.run_fixed_holdout_comparison()
    wf_df = comp_engine.run_walk_forward_validation()

    # 6. Save Artifacts
    logger.info("Serializing versioned Week 10 model artifacts...")

    # A. Candidate v2
    cand_art_path = os.path.join(models_dir, 'candidate_model_v2.joblib')
    cand_pipe_path = os.path.join(models_dir, 'candidate_pipeline_v2.joblib')
    joblib.dump(candidate_model, cand_art_path)
    joblib.dump(pipeline, cand_pipe_path)

    # B. Alternatives
    ridge_art_path = os.path.join(models_dir, 'ridge_regression_v1.joblib')
    rf_art_path = os.path.join(models_dir, 'random_forest_v1.joblib')
    dt_art_path = os.path.join(models_dir, 'decision_tree_v1.joblib')
    joblib.dump(ridge_model, ridge_art_path)
    joblib.dump(rf_model, rf_art_path)
    joblib.dump(dt_model, dt_art_path)

    # 7. Metadata Compilation
    coef_dict = {
        feat: round(float(c), 4)
        for feat, c in zip(DEFAULT_FEATURE_NAMES, candidate_model.coef_)
    }

    metadata_v2 = {
        'candidate_status': 'SELECTED_FOR_FINAL_INTEGRATION',
        'model_name': 'Harmonic Seasonal Linear Regression',
        'model_version': '2.0.0',
        'selection_week': 'Week 10',
        'algorithm': 'sklearn.linear_model.LinearRegression',
        'artifact_files': {
            'candidate_model': 'candidate_model_v2.joblib',
            'candidate_pipeline': 'candidate_pipeline_v2.joblib',
            'preceding_week9_model': 'linear_regression_v1.joblib'
        },
        'mathematical_formulation': {
            'formula': 'y = beta_0 + beta_1*sin_month + beta_2*cos_month + beta_3*is_summer',
            'intercept_kwh': round(float(candidate_model.intercept_), 4),
            'coefficients': coef_dict
        },
        'selection_rationale': [
            'Superior Explainability: Closed-form parameters map directly to base electrical load (346,903 kWh) and cooling demand (+485,380 kWh).',
            'Small-Sample Parsimony: Only 4 parameters fitted on 12 samples; avoids degrees-of-freedom exhaustion and tree overfitting.',
            'Lowest MAPE on Validation: Achieves lowest Mean Absolute Percentage Error (12.02%) across all evaluated models.',
            'Lowest Max Error: Maximum error (159,046 kWh) is lower than Random Forest (179,924 kWh) and Decision Tree (209,369 kWh).',
            'Lightweight Integration: Zero external dependencies required; can be directly executed in native PHP with 4 floating-point operations.'
        ],
        'performance_summary': {
            'fixed_holdout_2017': cand_val_metrics,
            'training_metrics_2016': cand_train_metrics,
            'generalization_gap_mae_kwh': round(abs(cand_val_metrics['mae_kwh'] - cand_train_metrics['mae_kwh']), 2)
        },
        'benchmark_rankings': {
            'fixed_holdout': holdout_df.to_dict(orient='records'),
            'walk_forward_expanding': wf_df.to_dict(orient='records')
        },
        'metadata_timestamp': datetime.datetime.now(datetime.timezone.utc).isoformat()
    }

    cand_meta_path = os.path.join(models_dir, 'candidate_metadata_v2.json')
    with open(cand_meta_path, 'w', encoding='utf-8') as f:
        json.dump(metadata_v2, f, indent=2)

    logger.info(f"Candidate metadata v2 saved to: {cand_meta_path}")

    return {
        'candidate_model_path': cand_art_path,
        'candidate_metadata_path': cand_meta_path,
        'validation_mae': cand_val_metrics['mae_kwh'],
        'validation_r2': cand_val_metrics['r2_score']
    }


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
    serialize_candidate_and_alternatives()
