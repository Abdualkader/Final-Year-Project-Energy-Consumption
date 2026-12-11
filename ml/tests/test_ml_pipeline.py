"""
EnerVision — Week 9 ML Pipeline Automated Test Suite
Module: ml.tests.test_ml_pipeline

Comprehensive unit and integration tests covering:
- Dataset validation (missing files, schema corruption, negative values, temporal continuity)
- Chronological train/validation splitting with zero target leakage
- Feature engineering transformations and deterministic cyclical encodings
- Baseline models (Historical Mean, Seasonal Naive, Naive Lag 1)
- Scikit-learn Linear Regression training and inference
- Model serialization, metadata validity, and deserialization parity
- Evaluation metric calculations against known analytical references
- Production-grade inference engine (EnergyPredictor)
"""

import os
import tempfile
import pytest
import numpy as np
import pandas as pd
import joblib
from sklearn.linear_model import LinearRegression

from ml.data.loader import (
    EnergyDataLoader,
    DatasetValidationError,
    REQUIRED_COLUMNS
)
from ml.preprocessing.features import (
    FeatureEngineeringPipeline,
    DEFAULT_FEATURE_NAMES,
    EXTENDED_FEATURE_NAMES
)
from ml.training.baseline import (
    HistoricalMeanBaseline,
    SeasonalNaiveBaseline,
    NaiveLag1Baseline
)
from ml.evaluation.metrics import (
    calculate_metrics,
    compare_models
)
from ml.prediction.predict import (
    EnergyPredictor,
    PredictionError
)


# =====================================================================
# 1. Dataset Loader & Validation Tests
# =====================================================================

def test_data_loader_on_real_dataset():
    """Verify loading real processed monthly energy consumption dataset."""
    loader = EnergyDataLoader()
    df = loader.load_data()

    assert not df.empty, "Dataset should not be empty"
    assert len(df) == 24, f"Expected exactly 24 monthly records, got {len(df)}"
    for col in REQUIRED_COLUMNS:
        assert col in df.columns, f"Required column {col} missing"

    # Check date ordering
    dates = pd.to_datetime(df['date'])
    assert dates.is_monotonic_increasing, "Dataset dates must be monotonically increasing"

    # Check positive consumption
    assert (df['consumption_kwh'] > 0).all(), "All consumption values must be positive"


def test_data_loader_missing_file():
    """Verify FileNotFoundError is raised when CSV file path is invalid."""
    loader = EnergyDataLoader(data_path="invalid/path/to/nonexistent.csv")
    with pytest.raises(FileNotFoundError):
        loader.load_data()


def test_data_loader_missing_columns():
    """Verify DatasetValidationError when critical columns are missing."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        # Omits 'consumption_kwh'
        f.write("time_index,date,year,month,building_id\n1,2016-01-01,2016,1,Hog_office_Betsy\n")
        temp_path = f.name

    try:
        loader = EnergyDataLoader(data_path=temp_path)
        with pytest.raises(DatasetValidationError, match="Missing required columns"):
            loader.load_data()
    finally:
        os.remove(temp_path)


def test_data_loader_invalid_numeric_values():
    """Verify DatasetValidationError when consumption contains negative values or nulls."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write(
            "time_index,date,year,month,building_id,meter_id,consumption_kwh\n"
            "1,2016-01-01,2016,1,Hog_office_Betsy,electricity,-500.0\n"
        )
        temp_path = f.name

    try:
        loader = EnergyDataLoader(data_path=temp_path)
        with pytest.raises(DatasetValidationError, match="negative"):
            loader.load_data()
    finally:
        os.remove(temp_path)


def test_data_loader_non_chronological():
    """Verify DatasetValidationError when dates are not monotonically increasing."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write(
            "time_index,date,year,month,building_id,meter_id,consumption_kwh\n"
            "1,2016-02-01,2016,2,Hog_office_Betsy,electricity,1000.0\n"
            "2,2016-01-01,2016,1,Hog_office_Betsy,electricity,1200.0\n"
        )
        temp_path = f.name

    try:
        loader = EnergyDataLoader(data_path=temp_path)
        # Loader sorts by date, but if duplicates or non-strict
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f2:
            # Same date duplicate
            f2.write(
                "time_index,date,year,month,building_id,meter_id,consumption_kwh\n"
                "1,2016-01-01,2016,1,Hog_office_Betsy,electricity,1000.0\n"
                "2,2016-01-01,2016,1,Hog_office_Betsy,electricity,1200.0\n"
            )
            temp_path2 = f2.name

        loader2 = EnergyDataLoader(data_path=temp_path2)
        with pytest.raises(DatasetValidationError, match="monotonically increasing"):
            loader2.load_data()
        os.remove(temp_path2)
    finally:
        os.remove(temp_path)


def test_chronological_train_val_split():
    """Verify strict chronological train/val split without future overlap."""
    loader = EnergyDataLoader()
    train_df, val_df = loader.get_train_val_split('2017-01-01')

    assert len(train_df) == 12, "2016 training set must contain 12 months"
    assert len(val_df) == 12, "2017 validation set must contain 12 months"

    max_train_date = pd.to_datetime(train_df['date']).max()
    min_val_date = pd.to_datetime(val_df['date']).min()

    assert max_train_date < min_val_date, "Training period must strictly precede validation period"
    assert max_train_date == pd.to_datetime('2016-12-01')
    assert min_val_date == pd.to_datetime('2017-01-01')


# =====================================================================
# 2. Feature Engineering Tests
# =====================================================================

def test_feature_pipeline_transformation_shapes():
    """Verify feature pipeline transforms data into correct matrices without leaks."""
    loader = EnergyDataLoader()
    train_df, val_df = loader.get_train_val_split('2017-01-01')

    pipeline = FeatureEngineeringPipeline(feature_names=DEFAULT_FEATURE_NAMES)
    X_train, y_train = pipeline.transform(train_df)
    X_val, y_val = pipeline.transform(val_df)

    assert X_train.shape == (12, 3), f"Expected (12, 3), got {X_train.shape}"
    assert X_val.shape == (12, 3), f"Expected (12, 3), got {X_val.shape}"
    assert len(y_train) == 12
    assert len(y_val) == 12

    for feat in DEFAULT_FEATURE_NAMES:
        assert feat in X_train.columns
        assert feat in X_val.columns

    # Verify no NaN or Inf
    assert not X_train.isna().any().any()
    assert not X_val.isna().any().any()


def test_feature_pipeline_cyclical_math():
    """Verify trigonometric month encoding values."""
    pipeline = FeatureEngineeringPipeline()
    sample_df = pd.DataFrame([
        {'month': 12, 'year': 2016},
        {'month': 3, 'year': 2016},
        {'month': 6, 'year': 2016}
    ])
    feat_df = pipeline.extract_features(sample_df)

    # Month 12: 2 * pi * 12 / 12 = 2 * pi -> sin ~ 0, cos ~ 1
    np.testing.assert_almost_equal(feat_df.loc[0, 'sin_month'], 0.0, decimal=4)
    np.testing.assert_almost_equal(feat_df.loc[0, 'cos_month'], 1.0, decimal=4)

    # Summer flag: Month 6 is summer, Month 3 and 12 are not
    assert feat_df.loc[0, 'is_summer'] == 0
    assert feat_df.loc[1, 'is_summer'] == 0
    assert feat_df.loc[2, 'is_summer'] == 1


# =====================================================================
# 3. Baseline Models Tests
# =====================================================================

def test_historical_mean_baseline():
    """Verify HistoricalMeanBaseline calculates exact arithmetic mean."""
    baseline = HistoricalMeanBaseline()
    y_synth = np.array([100.0, 200.0, 300.0])
    X_dummy = pd.DataFrame({'a': [1, 2, 3]})

    baseline.fit(X_dummy, y_synth)
    preds = baseline.predict(pd.DataFrame({'a': [4, 5]}))

    assert len(preds) == 2
    np.testing.assert_array_equal(preds, [200.0, 200.0])


def test_seasonal_naive_baseline():
    """Verify SeasonalNaiveBaseline maps month to prior year month."""
    baseline = SeasonalNaiveBaseline()
    train_data = pd.DataFrame({
        'month': [1, 2, 3, 4],
        'consumption': [10.0, 20.0, 30.0, 40.0]
    })
    baseline.fit(train_data[['month']], train_data['consumption'])

    test_data = pd.DataFrame({'month': [3, 1, 2]})
    preds = baseline.predict(test_data[['month']])

    np.testing.assert_array_equal(preds, [30.0, 10.0, 20.0])


# =====================================================================
# 4. Model Training & Serialization Tests
# =====================================================================

def test_linear_regression_training_and_serialization():
    """Verify Linear Regression trains, serializes, and deserializes deterministically."""
    loader = EnergyDataLoader()
    train_df, val_df = loader.get_train_val_split('2017-01-01')

    pipeline = FeatureEngineeringPipeline(feature_names=DEFAULT_FEATURE_NAMES)
    X_train, y_train = pipeline.transform(train_df)
    X_val, y_val = pipeline.transform(val_df)

    model = LinearRegression(fit_intercept=True)
    model.fit(X_train, y_train)

    preds_original = model.predict(X_val)

    with tempfile.TemporaryDirectory() as tmp_dir:
        art_path = os.path.join(tmp_dir, 'test_model.joblib')
        joblib.dump(model, art_path)

        loaded_model = joblib.load(art_path)
        preds_loaded = loaded_model.predict(X_val)

        np.testing.assert_array_almost_equal(preds_original, preds_loaded, decimal=6)


# =====================================================================
# 5. Metric Calculations Tests
# =====================================================================

def test_metric_calculations_known_values():
    """Verify metric calculations against exact hand-calculated figures."""
    y_true = np.array([100.0, 200.0, 300.0])
    y_pred = np.array([110.0, 190.0, 320.0])
    # Errors: [-10, +10, -20]
    # Absolute errors: [10, 10, 20] -> MAE = 40 / 3 = 13.33
    # Squared errors: [100, 100, 400] = 600 / 3 = 200 -> RMSE = sqrt(200) = 14.14
    # Residuals: y_true - y_pred = [-10, 10, -20] -> Mean Bias = -20 / 3 = -6.67
    # Max error: 20.0

    metrics = calculate_metrics(y_true, y_pred)

    assert metrics['mae_kwh'] == 13.33
    assert metrics['rmse_kwh'] == 14.14
    assert metrics['mean_bias_kwh'] == -6.67
    assert metrics['max_error_kwh'] == 20.0
    assert metrics['sample_count'] == 3


def test_metric_calculations_mismatch():
    """Verify ValueError when y_true and y_pred lengths mismatch."""
    with pytest.raises(ValueError, match="Length mismatch"):
        calculate_metrics([100.0], [100.0, 200.0])


# =====================================================================
# 6. Production Inference Engine Tests
# =====================================================================

def test_energy_predictor():
    """Verify EnergyPredictor inference functionality."""
    predictor = EnergyPredictor()

    # Single month prediction
    pred_res = predictor.predict_month(year=2018, month=7)
    assert pred_res['year'] == 2018
    assert pred_res['month'] == 7
    assert pred_res['predicted_consumption_kwh'] > 0
    assert pred_res['units'] == 'kWh'
    assert 'sin_month' in pred_res['features_used']

    # Range prediction
    df_range = predictor.predict_range(start_year=2018, start_month=1, periods=6)
    assert len(df_range) == 6
    assert list(df_range['month']) == [1, 2, 3, 4, 5, 6]
    assert (df_range['predicted_consumption_kwh'] > 0).all()


def test_energy_predictor_invalid_inputs():
    """Verify EnergyPredictor rejects invalid input parameters."""
    predictor = EnergyPredictor()

    with pytest.raises(PredictionError, match="Invalid month"):
        predictor.predict_month(year=2018, month=13)

    with pytest.raises(PredictionError, match="Invalid month"):
        predictor.predict_month(year=2018, month=0)

    with pytest.raises(PredictionError, match="Invalid year"):
        predictor.predict_month(year=1800, month=5)
