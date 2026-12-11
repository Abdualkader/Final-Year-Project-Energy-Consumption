"""
EnerVision — Feature Engineering Pipeline
Module: ml.preprocessing.features

Constructs explainable, leak-free feature representations for monthly energy prediction.
Transforms temporal and calendar variables into cyclical, seasonal, and trend components.
"""

import logging
from typing import List, Tuple, Optional
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)

# Standard core feature names (Robust harmonic seasonal representation)
DEFAULT_FEATURE_NAMES = [
    'sin_month',
    'cos_month',
    'is_summer'
]

# Extended feature pool for exploratory comparisons
EXTENDED_FEATURE_NAMES = [
    'time_index',
    'quarter',
    'is_summer',
    'sin_month',
    'cos_month',
    'hours_in_month'
]


class FeatureEngineeringPipeline:
    """
    Transforms raw monthly data into ML feature matrix X and target vector y.
    Prevents target leakage by computing features solely from available temporal attributes.
    """

    def __init__(
        self,
        target_col: str = 'consumption_kwh',
        feature_names: Optional[List[str]] = None,
        include_lag: bool = False
    ):
        self.target_col = target_col
        self.include_lag = include_lag
        self.feature_names = feature_names or (
            list(DEFAULT_FEATURE_NAMES) + (['lag_1_consumption'] if include_lag else [])
        )

    def extract_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Extracts temporal, cyclical, and calendar features from a monthly DataFrame.

        Args:
            df: DataFrame containing at least 'month', 'year', and optionally 'time_index', 'consumption_kwh'.

        Returns:
            pd.DataFrame: Augmented DataFrame with feature columns.
        """
        df_feat = df.copy()

        # 1. Continuous chronological index
        if 'time_index' not in df_feat.columns:
            if 'date' in df_feat.columns:
                df_feat = df_feat.sort_values(by='date').reset_index(drop=True)
            df_feat['time_index'] = np.arange(1, len(df_feat) + 1)

        # 2. Calendar quarter (1 to 4)
        df_feat['quarter'] = ((df_feat['month'] - 1) // 3) + 1

        # 3. Summer cooling surge indicator (June, July, August, September)
        df_feat['is_summer'] = df_feat['month'].isin([6, 7, 8, 9]).astype(int)

        # 4. Cyclical trigonometric month representations
        # Using 2 * pi * month / 12 maps months 1..12 to unit circle smoothly
        angles = 2 * np.pi * df_feat['month'] / 12.0
        df_feat['sin_month'] = np.sin(angles).round(6)
        df_feat['cos_month'] = np.cos(angles).round(6)

        # 5. Hours in month (accounting for leap year if applicable)
        if 'hours_count' in df_feat.columns:
            df_feat['hours_in_month'] = df_feat['hours_count']
        elif 'hours_in_month' not in df_feat.columns:
            # Calculate from year and month
            def get_month_hours(row):
                y = int(row['year'])
                m = int(row['month'])
                is_leap = (y % 4 == 0 and y % 100 != 0) or (y % 400 == 0)
                days_map = {1: 31, 2: 29 if is_leap else 28, 3: 31, 4: 30, 5: 31, 6: 30,
                            7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31}
                return days_map.get(m, 30) * 24

            df_feat['hours_in_month'] = df_feat.apply(get_month_hours, axis=1)

        # 6. Optional strictly lagged feature (t - 1)
        if self.include_lag:
            if self.target_col in df_feat.columns:
                df_feat['lag_1_consumption'] = df_feat[self.target_col].shift(1)
            else:
                df_feat['lag_1_consumption'] = np.nan

        return df_feat

    def transform(
        self,
        df: pd.DataFrame
    ) -> Tuple[pd.DataFrame, Optional[pd.Series]]:
        """
        Transforms input DataFrame into feature matrix X and target y.

        Args:
            df: Raw monthly DataFrame.

        Returns:
            Tuple of (X DataFrame, y Series or None).
        """
        df_feat = self.extract_features(df)

        # If lag was requested, drop the first row where lag is NaN
        if self.include_lag:
            df_feat = df_feat.dropna(subset=['lag_1_consumption']).reset_index(drop=True)

        # Validate feature columns exist
        missing = [f for f in self.feature_names if f not in df_feat.columns]
        if missing:
            raise KeyError(f"Failed to generate required feature columns: {missing}")

        X = df_feat[self.feature_names].copy()

        y = None
        if self.target_col in df_feat.columns:
            y = df_feat[self.target_col].copy()

        return X, y
