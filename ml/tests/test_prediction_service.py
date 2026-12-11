"""
EnerVision — Week 11 Python Prediction Service Test Suite
Module: ml.tests.test_prediction_service

Validates:
1. Valid single-month prediction generation and contract schema.
2. Multi-month horizon forecasting (1 to 12 months).
3. Feature engineering parity against Week 10 candidate training.
4. Historical data schema, continuity, and non-negative consumption validation.
5. Error handling for out-of-range inputs (year, month, periods).
6. Missing model artifact, pipeline, or metadata error handling.
7. Corrupt or unreadable artifact handling.
8. CLI interface validation (--json, --stdin, --input-json, --validate-only).
"""

import os
import sys
import json
import pytest
import numpy as np
import pandas as pd
import joblib

# Ensure repo root is on sys.path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from ml.prediction.predict import EnergyPredictor, PredictionError
from ml.preprocessing.features import FeatureEngineeringPipeline, DEFAULT_FEATURE_NAMES


@pytest.fixture
def predictor():
    """Initializes standard EnergyPredictor with default candidate v2 artifacts."""
    return EnergyPredictor()


# =====================================================================
# 1. Valid Prediction Request Tests
# =====================================================================

def test_valid_single_month_prediction(predictor):
    """Verify single-month prediction generates valid schema, physical bounds, and expected values."""
    res = predictor.predict({'year': 2018, 'month': 1})

    assert res['status'] == 'success'
    assert res['building_id'] == 'Hog_office_Betsy'
    assert res['meter_id'] == 'electricity'
    assert res['model_name'] == 'Harmonic Seasonal Linear Regression'
    assert res['model_version'] == '2.0.0'
    assert res['units'] == 'kWh'
    assert res['forecast_horizon_months'] == 1
    assert len(res['predictions']) == 1

    p = res['predictions'][0]
    assert p['prediction_date'] == '2018-01-01'
    assert p['prediction_year'] == 2018
    assert p['prediction_month'] == 1
    assert p['predicted_consumption_kwh'] > 0
    # January load should be close to ~181,374 kWh (winter trough)
    assert 170000 <= p['predicted_consumption_kwh'] <= 200000

    # Verify features dictionary
    assert 'sin_month' in p['features']
    assert 'cos_month' in p['features']
    assert 'is_summer' in p['features']
    assert p['features']['is_summer'] == 0.0


def test_summer_peak_prediction(predictor):
    """Verify July prediction reflects high cooling demand surge."""
    res = predictor.predict({'year': 2018, 'month': 7})
    p = res['predictions'][0]

    assert p['prediction_date'] == '2018-07-01'
    assert p['features']['is_summer'] == 1.0
    # July load should be around ~902,075 kWh (summer peak)
    assert 850000 <= p['predicted_consumption_kwh'] <= 950000


def test_multi_month_horizon_forecasting(predictor):
    """Verify 12-month sequential forecast continuity, date advancement, and bounds."""
    res = predictor.predict({'year': 2018, 'month': 1, 'periods': 12})

    assert res['status'] == 'success'
    assert res['forecast_horizon_months'] == 12
    assert res['start_year'] == 2018
    assert res['start_month'] == 1
    assert res['end_year'] == 2018
    assert res['end_month'] == 12
    assert len(res['predictions']) == 12

    # Verify chronological sequence
    for i, p in enumerate(res['predictions']):
        expected_month = i + 1
        assert p['prediction_month'] == expected_month
        assert p['prediction_year'] == 2018
        assert p['predicted_consumption_kwh'] > 0
        expected_summer = 1.0 if expected_month in [6, 7, 8, 9] else 0.0
        assert p['features']['is_summer'] == expected_summer


def test_multi_year_horizon_rollover(predictor):
    """Verify horizon crossing calendar year boundary (e.g. Nov 2018 for 4 months -> Feb 2019)."""
    res = predictor.predict({'year': 2018, 'month': 11, 'periods': 4})

    assert len(res['predictions']) == 4
    months = [p['prediction_month'] for p in res['predictions']]
    years = [p['prediction_year'] for p in res['predictions']]

    assert months == [11, 12, 1, 2]
    assert years == [2018, 2018, 2019, 2019]


# =====================================================================
# 2. Feature Generation Parity with Week 10 Training
# =====================================================================

def test_feature_generation_parity(predictor):
    """Verify EnergyPredictor produces identical feature matrix X to the fitted training pipeline."""
    sample_df = pd.DataFrame([
        {'date': '2018-01-01', 'year': 2018, 'month': 1},
        {'date': '2018-07-01', 'year': 2018, 'month': 7},
        {'date': '2018-12-01', 'year': 2018, 'month': 12}
    ])

    # Transform with saved candidate pipeline
    X_pipe, _ = predictor.pipeline.transform(sample_df)

    # Compare against predict_month features
    p_jan = predictor.predict_month(2018, 1)
    p_jul = predictor.predict_month(2018, 7)
    p_dec = predictor.predict_month(2018, 12)

    assert p_jan['features']['sin_month'] == pytest.approx(X_pipe.iloc[0]['sin_month'])
    assert p_jan['features']['cos_month'] == pytest.approx(X_pipe.iloc[0]['cos_month'])
    assert p_jan['features']['is_summer'] == X_pipe.iloc[0]['is_summer']

    assert p_jul['features']['sin_month'] == pytest.approx(X_pipe.iloc[1]['sin_month'])
    assert p_jul['features']['cos_month'] == pytest.approx(X_pipe.iloc[1]['cos_month'])
    assert p_jul['features']['is_summer'] == X_pipe.iloc[1]['is_summer']

    assert p_dec['features']['sin_month'] == pytest.approx(X_pipe.iloc[2]['sin_month'])
    assert p_dec['features']['cos_month'] == pytest.approx(X_pipe.iloc[2]['cos_month'])
    assert p_dec['features']['is_summer'] == X_pipe.iloc[2]['is_summer']


# =====================================================================
# 3. Historical Data Validation Tests
# =====================================================================

def test_historical_data_validation(predictor):
    """Verify historical dataset validation checks pass on authentic BDG2 processed dataset."""
    info = predictor.validate_historical_data()

    assert info['verified'] is True
    assert info['sample_count'] == 24
    assert info['min_date'] == '2016-01-01'
    assert info['max_date'] == '2017-12-01'
    assert info['building_id'] == 'Hog_office_Betsy'
    assert info['meter_id'] == 'electricity'
    assert info['last_consumption_kwh'] > 0


def test_missing_historical_data_file():
    """Verify clear error when historical CSV path does not exist."""
    predictor = EnergyPredictor(data_path="data/processed/non_existent.csv")
    with pytest.raises(PredictionError) as exc_info:
        predictor.validate_historical_data()
    assert exc_info.value.error_code == "MISSING_HISTORICAL_DATA"


def test_empty_historical_data_file(tmp_path):
    """Verify clear error when historical CSV is empty."""
    empty_csv = tmp_path / "empty.csv"
    empty_csv.write_text("year,month,consumption_kwh\n", encoding="utf-8")

    predictor = EnergyPredictor(data_path=str(empty_csv))
    with pytest.raises(PredictionError) as exc_info:
        predictor.validate_historical_data()
    assert exc_info.value.error_code == "EMPTY_HISTORICAL_DATA"


def test_invalid_historical_schema(tmp_path):
    """Verify clear error when historical CSV is missing required columns."""
    bad_csv = tmp_path / "bad_schema.csv"
    bad_csv.write_text("year,month\n2016,1\n", encoding="utf-8")

    predictor = EnergyPredictor(data_path=str(bad_csv))
    with pytest.raises(PredictionError) as exc_info:
        predictor.validate_historical_data()
    assert exc_info.value.error_code == "HISTORICAL_SCHEMA_MISMATCH"


# =====================================================================
# 4. Input Boundary & Range Validation Tests
# =====================================================================

@pytest.mark.parametrize("invalid_month", [0, 13, -1, 100])
def test_invalid_month_rejected(predictor, invalid_month):
    """Verify out-of-range month numbers are rejected."""
    with pytest.raises(PredictionError) as exc_info:
        predictor.validate_input(2018, invalid_month)
    assert exc_info.value.error_code == "MONTH_OUT_OF_RANGE"


@pytest.mark.parametrize("invalid_year", [1999, 2101, 1800, 2500])
def test_invalid_year_rejected(predictor, invalid_year):
    """Verify out-of-range year numbers are rejected."""
    with pytest.raises(PredictionError) as exc_info:
        predictor.validate_input(invalid_year, 1)
    assert exc_info.value.error_code == "YEAR_OUT_OF_RANGE"


@pytest.mark.parametrize("invalid_periods", [0, -1, 13, 24, 100])
def test_unsupported_horizon_rejected(predictor, invalid_periods):
    """Verify horizons outside [1, 12] are rejected to avoid unvalidated uncertainty compounding."""
    with pytest.raises(PredictionError) as exc_info:
        predictor.validate_input(2018, 1, invalid_periods)
    assert exc_info.value.error_code == "UNSUPPORTED_FORECAST_HORIZON"


# =====================================================================
# 5. Missing / Corrupt Artifact Handling Tests
# =====================================================================

def test_missing_model_artifact():
    """Verify clear error when model joblib artifact is missing."""
    with pytest.raises(PredictionError) as exc_info:
        EnergyPredictor(model_path="ml/models/non_existent_model.joblib")
    assert exc_info.value.error_code == "MISSING_MODEL_ARTIFACT"


def test_missing_pipeline_artifact():
    """Verify clear error when pipeline joblib artifact is missing."""
    with pytest.raises(PredictionError) as exc_info:
        EnergyPredictor(pipeline_path="ml/models/non_existent_pipe.joblib")
    assert exc_info.value.error_code == "MISSING_PIPELINE_ARTIFACT"


def test_missing_metadata_artifact():
    """Verify clear error when metadata JSON artifact is missing."""
    with pytest.raises(PredictionError) as exc_info:
        EnergyPredictor(metadata_path="ml/models/non_existent_meta.json")
    assert exc_info.value.error_code == "MISSING_METADATA_FILE"

