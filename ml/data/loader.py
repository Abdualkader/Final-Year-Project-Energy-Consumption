"""
EnerVision — ML Data Loader Module
Module: ml.data.loader

Standardized data loader and schema validator for EnerVision monthly energy data.
Loads verified BDG2 monthly consumption records from data/processed/,
validates temporal continuity, data types, and required columns without modifying raw files.
"""

import os
import logging
from typing import Optional, Tuple
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)

# Required schema for monthly consumption data
REQUIRED_COLUMNS = [
    'time_index',
    'date',
    'year',
    'month',
    'building_id',
    'meter_id',
    'consumption_kwh'
]


class DatasetValidationError(Exception):
    """Raised when dataset fails validation constraints."""
    pass


class EnergyDataLoader:
    """
    Loads and validates the monthly energy consumption dataset.
    """

    def __init__(self, data_path: Optional[str] = None):
        """
        Initialize the loader. If data_path is None, defaults to the verified processed dataset.
        """
        if data_path is None:
            # Default to repo root relative data/processed/monthly_energy_consumption.csv
            base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
            self.data_path = os.path.join(base_dir, 'data', 'processed', 'monthly_energy_consumption.csv')
        else:
            self.data_path = data_path

    def load_data(self) -> pd.DataFrame:
        """
        Loads and validates the monthly dataset.

        Returns:
            pd.DataFrame: Clean, chronologically sorted DataFrame.

        Raises:
            FileNotFoundError: If the CSV file does not exist.
            DatasetValidationError: If columns, types, or chronological ordering are invalid.
        """
        if not os.path.exists(self.data_path):
            raise FileNotFoundError(f"Monthly energy dataset not found at: {self.data_path}")

        try:
            df = pd.read_csv(self.data_path)
        except Exception as e:
            raise DatasetValidationError(f"Failed to read CSV file: {str(e)}") from e

        if df.empty:
            raise DatasetValidationError("Dataset is empty.")

        # 1. Validate required columns
        missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
        if missing_cols:
            raise DatasetValidationError(f"Missing required columns in dataset: {missing_cols}")

        # 2. Validate types and conversions
        try:
            df['year'] = df['year'].astype(int)
            df['month'] = df['month'].astype(int)
            df['consumption_kwh'] = pd.to_numeric(df['consumption_kwh'], errors='coerce')
            df['date'] = pd.to_datetime(df['date'])
        except Exception as e:
            raise DatasetValidationError(f"Data type conversion failed: {str(e)}") from e

        if df['consumption_kwh'].isna().any():
            raise DatasetValidationError("Dataset contains non-numeric or null consumption_kwh values.")

        if (df['consumption_kwh'] < 0).any():
            raise DatasetValidationError("Dataset contains negative consumption_kwh values.")

        if ((df['month'] < 1) | (df['month'] > 12)).any():
            raise DatasetValidationError("Dataset contains invalid month values outside 1..12.")

        # 3. Sort chronologically
        df = df.sort_values(by=['date', 'year', 'month']).reset_index(drop=True)

        # 4. Check chronological continuity
        if len(df) > 1:
            diffs = df['date'].diff().dropna()
            # Verify monotonic strictly increasing
            if (df['date'].diff().dropna() <= pd.Timedelta(days=0)).any():
                raise DatasetValidationError("Dataset records are not strictly monotonically increasing in time.")

        # 5. Ensure time_index is monotonically 1..N
        df['time_index'] = np.arange(1, len(df) + 1)

        return df

    def get_train_val_split(
        self,
        split_date: str = '2017-01-01'
    ) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Splits data chronologically at split_date (default: 2016 train, 2017 val).

        Args:
            split_date: First date belonging to the validation set.

        Returns:
            Tuple of (train_df, val_df).
        """
        df = self.load_data()
        split_dt = pd.to_datetime(split_date)

        train_df = df[df['date'] < split_dt].copy().reset_index(drop=True)
        val_df = df[df['date'] >= split_dt].copy().reset_index(drop=True)

        if train_df.empty:
            raise DatasetValidationError(f"Training set is empty with split date {split_date}.")
        if val_df.empty:
            raise DatasetValidationError(f"Validation set is empty with split date {split_date}.")

        return train_df, val_df
