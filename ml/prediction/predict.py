"""
EnerVision — ML Prediction & Inference Module
Module: ml.prediction.predict

Provides standalone, verified inference for future monthly electricity consumption
using serialized model and feature pipeline artifacts (Candidate Model v2: Harmonic Seasonal Linear Regression).

Features:
- Validates input parameters (year, month, forecast horizon).
- Verifies historical data integrity and continuity.
- Computes leak-free harmonic and calendar features matching Week 10 candidate training.
- Supports recursive lag feeding if an autoregressive model pipeline is supplied.
- Emits standardized JSON output contract for PHP backend consumption.
- Strict error handling with user-safe structured error codes and messages.
- Full backward compatibility with Week 9 evaluation interfaces.
"""

import os
import sys
import json
import argparse
import datetime
from typing import Dict, Any, Optional, List
import pandas as pd
import numpy as np
import joblib

# Ensure repo root is on sys.path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from ml.preprocessing.features import FeatureEngineeringPipeline, DEFAULT_FEATURE_NAMES


class PredictionError(Exception):
    """Raised when prediction input, validation, or pipeline fails."""
    def __init__(self, message: str, error_code: str = "EXECUTION_ERROR", details: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.details = details or {}


class EnergyPredictor:
    """
    Production-ready inference interface for monthly energy prediction.
    Loads candidate model v2, feature pipeline, and metadata to generate future forecasts.
    """

    SUPPORTED_MIN_YEAR = 2000
    SUPPORTED_MAX_YEAR = 2100
    MAX_SUPPORTED_HORIZON = 12  # Maximum tested and validated forecast horizon (1 annual cycle)

    def __init__(
        self,
        model_path: Optional[str] = None,
        pipeline_path: Optional[str] = None,
        metadata_path: Optional[str] = None,
        data_path: Optional[str] = None
    ):
        models_dir = os.path.join(BASE_DIR, 'ml', 'models')
        data_dir = os.path.join(BASE_DIR, 'data', 'processed')

        # Default to Week 10 Candidate Model v2 (Harmonic Seasonal Linear Regression)
        self.model_path = model_path or os.path.join(models_dir, 'candidate_model_v2.joblib')
        self.pipeline_path = pipeline_path or os.path.join(models_dir, 'candidate_pipeline_v2.joblib')
        self.metadata_path = metadata_path or os.path.join(models_dir, 'candidate_metadata_v2.json')
        self.data_path = data_path or os.path.join(data_dir, 'monthly_energy_consumption.csv')

        self.model = None
        self.pipeline = None
        self.metadata = {}
        self._load_artifacts()

    def _load_artifacts(self) -> None:
        """Loads and verifies model artifacts and metadata with strict boundary checks."""
        if not os.path.exists(self.model_path):
            raise PredictionError(
                f"Model artifact not found: {os.path.basename(self.model_path)}",
                error_code="MISSING_MODEL_ARTIFACT",
                details={"model_path": self.model_path}
            )
        if not os.path.exists(self.pipeline_path):
            raise PredictionError(
                f"Pipeline artifact not found: {os.path.basename(self.pipeline_path)}",
                error_code="MISSING_PIPELINE_ARTIFACT",
                details={"pipeline_path": self.pipeline_path}
            )
        if not os.path.exists(self.metadata_path):
            raise PredictionError(
                f"Metadata file not found: {os.path.basename(self.metadata_path)}",
                error_code="MISSING_METADATA_FILE",
                details={"metadata_path": self.metadata_path}
            )

        try:
            self.model = joblib.load(self.model_path)
            self.pipeline: FeatureEngineeringPipeline = joblib.load(self.pipeline_path)
            with open(self.metadata_path, 'r', encoding='utf-8') as f:
                self.metadata = json.load(f)
        except Exception as e:
            raise PredictionError(
                f"Failed to load or deserialize ML artifacts: {str(e)}",
                error_code="CORRUPT_ARTIFACT",
                details={"exception": str(e)}
            ) from e

        # Verify model implementation
        if not hasattr(self.model, 'predict'):
            raise PredictionError(
                "Loaded model object does not implement predict().",
                error_code="INCOMPATIBLE_MODEL_TYPE"
            )

        # Verify pipeline attributes
        if not hasattr(self.pipeline, 'transform'):
            raise PredictionError(
                "Loaded pipeline object does not implement transform().",
                error_code="INCOMPATIBLE_PIPELINE_TYPE"
            )

    def validate_historical_data(self) -> Dict[str, Any]:
        """
        Validates historical monthly energy dataset existence, schema, and plausible ranges.
        Ensures baseline continuity without fabricating mock data.
        """
        if not os.path.exists(self.data_path):
            raise PredictionError(
                f"Historical data file not found: {os.path.basename(self.data_path)}",
                error_code="MISSING_HISTORICAL_DATA",
                details={"data_path": self.data_path}
            )

        try:
            df_hist = pd.read_csv(self.data_path)
        except Exception as e:
            raise PredictionError(
                f"Failed to read historical CSV: {str(e)}",
                error_code="UNREADABLE_HISTORICAL_DATA",
                details={"exception": str(e)}
            ) from e

        required_cols = ['year', 'month', 'consumption_kwh']
        missing_cols = [c for c in required_cols if c not in df_hist.columns]
        if missing_cols:
            raise PredictionError(
                f"Historical dataset missing required columns: {missing_cols}",
                error_code="HISTORICAL_SCHEMA_MISMATCH",
                details={"missing": missing_cols}
            )

        if len(df_hist) == 0:
            raise PredictionError(
                "Historical dataset is empty.",
                error_code="EMPTY_HISTORICAL_DATA"
            )

        # Validate numeric types and positive consumption
        if not np.issubdtype(df_hist['consumption_kwh'].dtype, np.number):
            raise PredictionError(
                "Historical consumption values must be numeric.",
                error_code="INVALID_HISTORICAL_DATA_TYPE"
            )

        if (df_hist['consumption_kwh'] < 0).any():
            raise PredictionError(
                "Historical dataset contains negative consumption values.",
                error_code="NEGATIVE_HISTORICAL_CONSUMPTION"
            )

        # Check chronological continuity
        dates = pd.to_datetime(df_hist['date']) if 'date' in df_hist.columns else pd.to_datetime(
            df_hist['year'].astype(str) + '-' + df_hist['month'].astype(str).str.zfill(2) + '-01'
        )
        if not dates.is_monotonic_increasing:
            raise PredictionError(
                "Historical records must be in strictly ascending chronological order.",
                error_code="NON_CHRONOLOGICAL_DATA"
            )

        return {
            'verified': True,
            'sample_count': int(len(df_hist)),
            'min_date': str(dates.min().strftime('%Y-%m-%d')),
            'max_date': str(dates.max().strftime('%Y-%m-%d')),
            'last_consumption_kwh': float(df_hist['consumption_kwh'].iloc[-1]),
            'building_id': str(df_hist['building_id'].iloc[0]) if 'building_id' in df_hist.columns else 'Hog_office_Betsy',
            'meter_id': str(df_hist['meter_id'].iloc[0]) if 'meter_id' in df_hist.columns else 'electricity'
        }

    def validate_input(self, year: int, month: int, periods: int = 1) -> None:
        """Validates requested target date and forecast horizon."""
        if not isinstance(year, (int, np.integer)):
            raise PredictionError(
                f"Invalid year: Year must be an integer, got {type(year).__name__}.",
                error_code="INVALID_YEAR_TYPE"
            )

        if year < self.SUPPORTED_MIN_YEAR or year > self.SUPPORTED_MAX_YEAR:
            raise PredictionError(
                f"Invalid year: Year {year} is out of supported range [{self.SUPPORTED_MIN_YEAR}, {self.SUPPORTED_MAX_YEAR}].",
                error_code="YEAR_OUT_OF_RANGE",
                details={"year": year, "min": self.SUPPORTED_MIN_YEAR, "max": self.SUPPORTED_MAX_YEAR}
            )

        if not isinstance(month, (int, np.integer)):
            raise PredictionError(
                f"Invalid month: Month must be an integer, got {type(month).__name__}.",
                error_code="INVALID_MONTH_TYPE"
            )

        if month < 1 or month > 12:
            raise PredictionError(
                f"Invalid month: {month}. Must be an integer between 1 and 12.",
                error_code="MONTH_OUT_OF_RANGE",
                details={"month": month}
            )

        if not isinstance(periods, (int, np.integer)):
            raise PredictionError(
                f"Periods must be an integer, got {type(periods).__name__}.",
                error_code="INVALID_PERIODS_TYPE"
            )

        if periods < 1 or periods > self.MAX_SUPPORTED_HORIZON:
            raise PredictionError(
                f"Forecast horizon must be between 1 and {self.MAX_SUPPORTED_HORIZON} months (got {periods}). "
                "Longer horizons compound uncertainty beyond validated empirical bounds.",
                error_code="UNSUPPORTED_FORECAST_HORIZON",
                details={"requested_periods": periods, "max_supported": self.MAX_SUPPORTED_HORIZON}
            )

    def predict_month(
        self,
        year: int,
        month: int,
        lag_consumption: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Generates single-month energy prediction.

        Args:
            year: Target calendar year (e.g. 2018).
            month: Target calendar month (1 to 12).
            lag_consumption: Optional lag_1 consumption (kWh) for autoregressive pipelines.

        Returns:
            Dict containing predicted consumption, raw output, date, and feature values.
        """
        self.validate_input(year, month, periods=1)

        date_str = f"{year:04d}-{int(month):02d}-01"
        row_dict: Dict[str, Any] = {
            'date': pd.to_datetime(date_str),
            'year': int(year),
            'month': int(month)
        }

        # Check if pipeline includes lag
        pipeline_features = getattr(self.pipeline, 'feature_names', DEFAULT_FEATURE_NAMES)
        uses_lag = 'lag_1_consumption' in pipeline_features

        if uses_lag:
            if lag_consumption is None:
                # Retrieve from historical data
                hist_info = self.validate_historical_data()
                lag_consumption = hist_info['last_consumption_kwh']
            row_dict['consumption_kwh'] = float(lag_consumption)

        input_df = pd.DataFrame([row_dict])
        X, _ = self.pipeline.transform(input_df)

        pred_kwh = float(self.model.predict(X)[0])

        # Enforce physical reality constraint (electricity consumption cannot be negative)
        clamped_kwh = max(0.0, round(pred_kwh, 3))

        feature_values = {col: float(X[col].iloc[0]) for col in X.columns}

        return {
            'date': date_str,
            'prediction_date': date_str,
            'year': int(year),
            'prediction_year': int(year),
            'month': int(month),
            'prediction_month': int(month),
            'predicted_consumption_kwh': clamped_kwh,
            'raw_model_output_kwh': round(pred_kwh, 4),
            'features': feature_values,
            'features_used': feature_values,
            'units': 'kWh',
            'building_id': self.metadata.get('target', {}).get('building_id', 'Hog_office_Betsy'),
            'meter_id': self.metadata.get('target', {}).get('meter_id', 'electricity'),
            'model_name': self.metadata.get('model_name', 'Harmonic Seasonal Linear Regression'),
            'model_version': self.metadata.get('model_version', '2.0.0')
        }

    def predict_horizon(
        self,
        start_year: int,
        start_month: int,
        periods: int = 1
    ) -> List[Dict[str, Any]]:
        """
        Generates consecutive monthly predictions for a future horizon (1..12 months).
        If the pipeline utilizes autoregressive lag, recursive forecasting feeds each step's
        predicted output as the lag input for the next month.

        Args:
            start_year: Starting calendar year.
            start_month: Starting calendar month (1..12).
            periods: Number of sequential months to forecast (1..12).

        Returns:
            List of prediction dictionary records.
        """
        self.validate_input(start_year, start_month, periods=periods)

        pipeline_features = getattr(self.pipeline, 'feature_names', DEFAULT_FEATURE_NAMES)
        uses_lag = 'lag_1_consumption' in pipeline_features

        # If lag is needed, prime with the most recent historical observation
        last_lag: Optional[float] = None
        if uses_lag:
            hist_info = self.validate_historical_data()
            last_lag = hist_info['last_consumption_kwh']

        predictions: List[Dict[str, Any]] = []
        cur_year = start_year
        cur_month = start_month

        for step in range(periods):
            pred = self.predict_month(cur_year, cur_month, lag_consumption=last_lag)
            predictions.append(pred)

            # In recursive mode, the predicted consumption feeds into next month's lag
            if uses_lag:
                last_lag = pred['predicted_consumption_kwh']

            cur_month += 1
            if cur_month > 12:
                cur_month = 1
                cur_year += 1

        return predictions

    def predict_range(
        self,
        start_year: int,
        start_month: int,
        periods: int = 12
    ) -> pd.DataFrame:
        """
        Generates sequential predictions formatted as a pandas DataFrame.
        Maintains backward compatibility with Week 9 evaluation interfaces.
        """
        preds = self.predict_horizon(start_year, start_month, periods)
        records = []
        for p in preds:
            records.append({
                'date': p['prediction_date'],
                'year': p['prediction_year'],
                'month': p['prediction_month'],
                'predicted_consumption_kwh': p['predicted_consumption_kwh'],
                'units': p['units']
            })
        return pd.DataFrame(records)

    def predict(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main execution entry point accepting a structured request dictionary.

        Args:
            request: Dictionary with keys:
                - year (int, required)
                - month (int, required)
                - periods (int, optional, default: 1)
                - building_id (str, optional)
                - meter_id (str, optional)

        Returns:
            Standardized JSON contract dictionary.
        """
        try:
            year = int(request['year'])
            month = int(request['month'])
            periods = int(request.get('periods', 1))
        except (KeyError, ValueError, TypeError) as e:
            raise PredictionError(
                f"Missing or invalid request parameters: {str(e)}. 'year' and 'month' must be integers.",
                error_code="INVALID_REQUEST_PARAMETERS"
            ) from e

        # Validate inputs
        self.validate_input(year, month, periods)

        # Validate historical data
        hist_info = self.validate_historical_data()

        # Generate predictions
        predictions = self.predict_horizon(year, month, periods)

        # Determine end year and end month
        last_pred = predictions[-1]
        end_year = last_pred['prediction_year']
        end_month = last_pred['prediction_month']

        building_id = request.get('building_id') or hist_info.get('building_id', 'Hog_office_Betsy')
        meter_id = request.get('meter_id') or hist_info.get('meter_id', 'electricity')
        model_name = self.metadata.get('model_name', 'Harmonic Seasonal Linear Regression')
        model_version = self.metadata.get('model_version', '2.0.0')

        notes = (
            f"EnerVision ML Inference Engine (Model: {model_name} v{model_version}). "
            f"Forecast Horizon: {periods} month(s). Historical Baseline: {hist_info['sample_count']} observations."
        )

        return {
            'status': 'success',
            'building_id': building_id,
            'meter_id': meter_id,
            'model_name': model_name,
            'model_version': model_version,
            'target_variable': 'consumption_kwh',
            'units': 'kWh',
            'forecast_horizon_months': periods,
            'start_year': year,
            'start_month': month,
            'end_year': end_year,
            'end_month': end_month,
            'predictions': predictions,
            'validation': {
                'historical_data_verified': True,
                'historical_sample_count': hist_info['sample_count'],
                'model_artifact_verified': True,
                'horizon_supported': True
            },
            'generation_timestamp': datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'notes': notes
        }


def main():
    """CLI handler supporting argument flags, JSON strings, and STDIN payloads."""
    parser = argparse.ArgumentParser(
        description="EnerVision Standalone Python Prediction Service (Week 11)",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument('--year', type=int, default=None, help="Target start year (e.g. 2018)")
    parser.add_argument('--month', type=int, default=None, help="Target start month (1..12)")
    parser.add_argument('--periods', type=int, default=1, help="Forecast horizon in months (1..12)")
    parser.add_argument('--building-id', type=str, default='Hog_office_Betsy', help="Building identifier")
    parser.add_argument('--meter-id', type=str, default='electricity', help="Meter identifier")
    parser.add_argument('--input-json', type=str, default=None, help="JSON input payload as string")
    parser.add_argument('--stdin', action='store_true', help="Read JSON input payload from standard input")
    parser.add_argument('--json', action='store_true', help="Format response as pure JSON to stdout")
    parser.add_argument('--validate-only', action='store_true', help="Validate artifacts and data without predicting")
    parser.add_argument('--model-path', type=str, default=None, help="Custom model artifact path")
    parser.add_argument('--pipeline-path', type=str, default=None, help="Custom pipeline artifact path")
    parser.add_argument('--metadata-path', type=str, default=None, help="Custom metadata path")
    parser.add_argument('--data-path', type=str, default=None, help="Custom historical dataset path")

    args = parser.parse_args()

    # Determine input parameters
    request_data: Dict[str, Any] = {}

    if args.stdin:
        try:
            stdin_content = sys.stdin.read().strip()
            if stdin_content:
                request_data = json.loads(stdin_content)
        except Exception as e:
            error_response = {
                'status': 'error',
                'error_code': 'INVALID_STDIN_JSON',
                'message': f"Failed to parse JSON from standard input: {str(e)}",
                'details': {'exception': str(e)}
            }
            print(json.dumps(error_response, indent=2))
            sys.exit(1)

    elif args.input_json:
        try:
            request_data = json.loads(args.input_json)
        except Exception as e:
            error_response = {
                'status': 'error',
                'error_code': 'INVALID_INPUT_JSON',
                'message': f"Failed to parse JSON argument: {str(e)}",
                'details': {'exception': str(e)}
            }
            print(json.dumps(error_response, indent=2))
            sys.exit(1)

    else:
        if args.year is not None:
            request_data['year'] = args.year
        if args.month is not None:
            request_data['month'] = args.month
        request_data['periods'] = args.periods
        request_data['building_id'] = args.building_id
        request_data['meter_id'] = args.meter_id

    try:
        predictor = EnergyPredictor(
            model_path=args.model_path,
            pipeline_path=args.pipeline_path,
            metadata_path=args.metadata_path,
            data_path=args.data_path
        )

        if args.validate_only:
            hist_info = predictor.validate_historical_data()
            res = {
                'status': 'success',
                'action': 'validate_only',
                'historical_data': hist_info,
                'model_name': predictor.metadata.get('model_name'),
                'model_version': predictor.metadata.get('model_version'),
                'supported_features': predictor.pipeline.feature_names
            }
            print(json.dumps(res, indent=2))
            sys.exit(0)

        # Require year and month for prediction
        if 'year' not in request_data or 'month' not in request_data:
            raise PredictionError(
                "Both 'year' and 'month' must be supplied for prediction.",
                error_code="MISSING_DATE_PARAMETERS"
            )

        response = predictor.predict(request_data)

        if args.json or args.stdin or args.input_json:
            print(json.dumps(response, indent=2))
        else:
            print(f"\n================ EnerVision Prediction Output ================")
            print(f"Building:       {response['building_id']} (Meter: {response['meter_id']})")
            print(f"Model:          {response['model_name']} (v{response['model_version']})")
            print(f"Horizon:        {response['forecast_horizon_months']} month(s) [{response['start_year']}-{response['start_month']:02d} to {response['end_year']}-{response['end_month']:02d}]")
            print(f"--------------------------------------------------------------")
            for p in response['predictions']:
                print(f"  • Date: {p['prediction_date']}  =>  Load: {p['predicted_consumption_kwh']:>12,f} kWh")
            print(f"==============================================================\n")

        sys.exit(0)

    except PredictionError as pe:
        error_response = {
            'status': 'error',
            'error_code': pe.error_code,
            'message': pe.message,
            'details': pe.details
        }
        print(json.dumps(error_response, indent=2))
        sys.exit(1)
    except Exception as e:
        error_response = {
            'status': 'error',
            'error_code': 'UNHANDLED_EXCEPTION',
            'message': f"Unexpected error during inference: {str(e)}",
            'details': {'exception_type': type(e).__name__}
        }
        print(json.dumps(error_response, indent=2))
        sys.exit(2)


if __name__ == '__main__':
    main()
