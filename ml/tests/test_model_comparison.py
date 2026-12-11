"""
EnerVision — Week 10 Model Comparison & Candidate Selection Test Suite
Module: ml.tests.test_model_comparison

Tests:
1. Determinism and reproducibility across repeated training runs
2. Time-aware validation integrity (Fixed Holdout & Walk-Forward Expanding Window)
3. Zero target leakage in feature construction
4. Candidate model v2 serialization, metadata completeness, and deserialization parity
5. Preservation of Week 9 baseline artifacts (linear_regression_v1.joblib)
6. Alternative models serialization (Ridge, Random Forest, Decision Tree)
7. Residual error analytics consistency
8. Error handling on invalid/missing datasets
"""

import os
import json
import pytest
import numpy as np
import pandas as pd
import joblib
from sklearn.linear_model import LinearRegression, Ridge

from ml.data.loader import EnergyDataLoader
from ml.preprocessing.features import FeatureEngineeringPipeline, DEFAULT_FEATURE_NAMES
from ml.evaluation.comparison import ModelComparisonEngine
from ml.evaluation.metrics import calculate_metrics, compare_models


# =====================================================================
# 1. Comparison Engine & Validation Protocols
# =====================================================================

def test_comparison_engine_fixed_holdout():
    """Verify ModelComparisonEngine produces valid multi-model holdout table."""
    engine = ModelComparisonEngine()
    comp_df, predictions, models = engine.run_fixed_holdout_comparison()

    assert not comp_df.empty, "Comparison table must not be empty"
    assert len(comp_df) >= 6, "Must benchmark at least 6 models/baselines"

    expected_cols = ['Model', 'MAE (kWh)', 'RMSE (kWh)', 'R² Score', 'MAPE (%)', 'Mean Bias (kWh)', 'Max Error (kWh)', 'Sample Size']
    for col in expected_cols:
        assert col in comp_df.columns, f"Missing required column: {col}"

    assert all(comp_df['Sample Size'] == 12), "All models must be evaluated on exactly 12 validation observations"


def test_comparison_engine_walk_forward():
    """Verify Walk-Forward Expanding Window validation across all 12 months."""
    engine = ModelComparisonEngine()
    wf_df = engine.run_walk_forward_validation()

    assert not wf_df.empty, "Walk-forward comparison table must not be empty"
    assert len(wf_df) >= 4, "Must evaluate at least 4 models in walk-forward mode"
    assert all(wf_df['Sample Size'] == 12), "Walk-forward must forecast 12 sequential months"


# =====================================================================
# 2. Training Determinism & Reproducibility
# =====================================================================

def test_training_determinism():
    """Verify repeated model training produces exact bit-for-bit identical coefficients."""
    loader = EnergyDataLoader()
    train_df, val_df = loader.get_train_val_split('2017-01-01')
    pipeline = FeatureEngineeringPipeline(feature_names=DEFAULT_FEATURE_NAMES)
    X_train, y_train = pipeline.transform(train_df)

    # Run 1
    m1 = LinearRegression(fit_intercept=True).fit(X_train, y_train)
    # Run 2
    m2 = LinearRegression(fit_intercept=True).fit(X_train, y_train)

    assert m1.intercept_ == m2.intercept_, "Intercept must be identical"
    np.testing.assert_array_equal(m1.coef_, m2.coef_, err_msg="Coefficients must be identical")


# =====================================================================
# 3. Candidate v2 Artifacts & Metadata Completeness
# =====================================================================

def test_candidate_v2_artifacts_exist_and_load():
    """Verify Week 10 candidate artifacts are present and can generate predictions."""
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    cand_model_path = os.path.join(base_dir, 'ml', 'models', 'candidate_model_v2.joblib')
    cand_pipe_path = os.path.join(base_dir, 'ml', 'models', 'candidate_pipeline_v2.joblib')
    cand_meta_path = os.path.join(base_dir, 'ml', 'models', 'candidate_metadata_v2.json')

    assert os.path.exists(cand_model_path), "candidate_model_v2.joblib must exist"
    assert os.path.exists(cand_pipe_path), "candidate_pipeline_v2.joblib must exist"
    assert os.path.exists(cand_meta_path), "candidate_metadata_v2.json must exist"

    model = joblib.load(cand_model_path)
    pipe = joblib.load(cand_pipe_path)
    assert hasattr(model, 'predict'), "Loaded candidate model must implement predict()"

    # Predict sample row
    sample_df = pd.DataFrame([{'date': '2018-07-01', 'year': 2018, 'month': 7}])
    X, _ = pipe.transform(sample_df)
    pred = model.predict(X)
    assert len(pred) == 1
    assert pred[0] > 0, "Predicted consumption must be positive"


def test_candidate_metadata_schema():
    """Verify candidate_metadata_v2.json contains required academic audit keys."""
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    cand_meta_path = os.path.join(base_dir, 'ml', 'models', 'candidate_metadata_v2.json')

    with open(cand_meta_path, 'r', encoding='utf-8') as f:
        meta = json.load(f)

    assert meta['candidate_status'] == 'SELECTED_FOR_FINAL_INTEGRATION'
    assert meta['model_version'] == '2.0.0'
    assert 'mathematical_formulation' in meta
    assert 'selection_rationale' in meta
    assert len(meta['selection_rationale']) >= 3
    assert 'performance_summary' in meta
    assert 'benchmark_rankings' in meta


# =====================================================================
# 4. Preservation of Week 9 Experiments (Zero Destructive Overwrite)
# =====================================================================

def test_week_9_artifacts_preserved():
    """Verify Week 9 v1 model artifacts are preserved intact without overwriting."""
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    w9_model_path = os.path.join(base_dir, 'ml', 'models', 'linear_regression_v1.joblib')
    w9_meta_path = os.path.join(base_dir, 'ml', 'models', 'model_metadata_v1.json')

    assert os.path.exists(w9_model_path), "linear_regression_v1.joblib must remain intact"
    assert os.path.exists(w9_meta_path), "model_metadata_v1.json must remain intact"

    # Verify Week 9 model loads and functions
    w9_model = joblib.load(w9_model_path)
    assert hasattr(w9_model, 'predict')


def test_alternative_models_saved():
    """Verify alternative exploratory models are serialized."""
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    models_dir = os.path.join(base_dir, 'ml', 'models')

    for name in ['ridge_regression_v1.joblib', 'random_forest_v1.joblib', 'decision_tree_v1.joblib']:
        p = os.path.join(models_dir, name)
        assert os.path.exists(p), f"Alternative artifact {name} must exist"
        loaded = joblib.load(p)
        assert hasattr(loaded, 'predict'), f"{name} must implement predict()"


# =====================================================================
# 5. Residual Analytics & Error Diagnostics
# =====================================================================

def test_residual_analysis_properties():
    """Verify residuals dataframe structure and statistical properties."""
    engine = ModelComparisonEngine()
    _, preds, _ = engine.run_fixed_holdout_comparison()
    res_df = engine.analyze_residuals(preds)

    assert len(res_df) == 12, "Residual breakdown must cover all 12 validation months"
    assert 'actual_kwh' in res_df.columns

    # Verify candidate residuals column exists
    cand_res_col = 'linear_regression_harmonic_residual_kwh'
    assert cand_res_col in res_df.columns

    # Verify no nulls
    assert not res_df[cand_res_col].isna().any()

    # Mean bias should be approximately -38,602.87 kWh
    mean_bias = res_df[cand_res_col].mean()
    np.testing.assert_almost_equal(mean_bias, -38602.87, decimal=1)


# =====================================================================
# 6. Target Leakage & Chronological Feature Construction
# =====================================================================

def test_no_target_leakage_in_feature_construction():
    """Assert that feature engineering on month t produces identical values regardless of y."""
    pipe = FeatureEngineeringPipeline(feature_names=DEFAULT_FEATURE_NAMES)

    df1 = pd.DataFrame([{'month': 7, 'year': 2017, 'consumption_kwh': 100.0}])
    df2 = pd.DataFrame([{'month': 7, 'year': 2017, 'consumption_kwh': 9999999.0}])

    X1, _ = pipe.transform(df1)
    X2, _ = pipe.transform(df2)

    pd.testing.assert_frame_equal(X1, X2, check_dtype=True)
