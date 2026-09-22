"""
Unit & Integration Tests for Week 2 Preprocessing Pipeline
File: tests/test_preprocessing.py
"""

import os
import pytest
import pandas as pd
import numpy as np
from ml.preprocessing.preprocess_electricity import ElectricityDataPreprocessor


@pytest.fixture(scope="module")
def preprocessor_output():
    """Runs the pipeline and provides the cleaned dataframe and output path."""
    output_path = 'data/processed/selected_building_electricity_clean.csv'
    preprocessor = ElectricityDataPreprocessor(
        raw_electricity_path='data/raw/electricity.csv',
        raw_metadata_path='data/raw/metadata.csv',
        building_id='Hog_office_Betsy',
        meter_id='electricity'
    )
    df = preprocessor.run(output_path=output_path)
    return df, output_path


def test_clean_file_exists(preprocessor_output):
    """Verifies that the cleaned output file exists on disk and is non-empty."""
    _, output_path = preprocessor_output
    assert os.path.exists(output_path), f"Output file does not exist at {output_path}"
    assert os.path.getsize(output_path) > 100000, "Cleaned file is unexpectedly small"


def test_row_and_column_counts(preprocessor_output):
    """Verifies that all 17,544 rows are preserved and all 12 columns are present."""
    df, _ = preprocessor_output
    expected_rows = 17544  # 8784 in 2016 (leap) + 8760 in 2017
    assert len(df) == expected_rows, f"Expected {expected_rows} rows, found {len(df)}"
    
    expected_columns = [
        'timestamp', 'building_id', 'meter_id', 'consumption_kwh',
        'year', 'month', 'day', 'hour', 'day_of_week', 'day_name',
        'is_weekend', 'quarter'
    ]
    assert list(df.columns) == expected_columns, f"Column mismatch. Found: {list(df.columns)}"


def test_building_and_meter_identity(preprocessor_output):
    """Verifies that building_id and meter_id strictly match the expected identifiers."""
    df, _ = preprocessor_output
    assert (df['building_id'] == 'Hog_office_Betsy').all(), "Unexpected building_id found"
    assert (df['meter_id'] == 'electricity').all(), "Unexpected meter_id found"


def test_no_null_values(preprocessor_output):
    """Verifies that no null or NaN values exist in any column."""
    df, _ = preprocessor_output
    null_counts = df.isna().sum()
    assert null_counts.sum() == 0, f"Found missing values in clean dataset:\n{null_counts[null_counts > 0]}"


def test_no_duplicate_timestamps(preprocessor_output):
    """Verifies that every timestamp is unique."""
    df, _ = preprocessor_output
    dup_count = df['timestamp'].duplicated().sum()
    assert dup_count == 0, f"Found {dup_count} duplicate timestamps"


def test_chronological_ordering(preprocessor_output):
    """Verifies that records are strictly chronologically ordered."""
    df, _ = preprocessor_output
    ts = pd.to_datetime(df['timestamp'])
    assert ts.is_monotonic_increasing, "Timestamps are not strictly monotonically increasing"
    
    # Check start and end dates
    assert ts.min() == pd.Timestamp('2016-01-01 00:00:00'), f"Incorrect start timestamp: {ts.min()}"
    assert ts.max() == pd.Timestamp('2017-12-31 23:00:00'), f"Incorrect end timestamp: {ts.max()}"
    
    # Check continuous 1-hour interval
    diffs = ts.diff()[1:]
    assert (diffs == pd.Timedelta(hours=1)).all(), "Found non-hourly gaps in timestamps"


def test_consumption_values_validity(preprocessor_output):
    """Verifies physical validity of electricity consumption values."""
    df, _ = preprocessor_output
    kwh = df['consumption_kwh']
    
    # All values must be strictly numeric
    assert pd.api.types.is_numeric_dtype(kwh), "consumption_kwh is not numeric"
    
    # Non-negative (physical constraint)
    assert (kwh >= 0).all(), "Found negative consumption values"
    
    # Base load verification (building operates continuously)
    assert kwh.min() > 50.0, f"Expected realistic minimum base load > 50 kWh, got {kwh.min()}"
    
    # Upper boundary verification (below impossible electrical threshold for facility)
    assert kwh.max() < 10000.0, f"Unrealistically high electricity reading: {kwh.max()}"


def test_calendar_features_integrity(preprocessor_output):
    """Verifies calendar feature derivation matches timestamps."""
    df, _ = preprocessor_output
    ts = pd.to_datetime(df['timestamp'])
    
    assert (df['year'] == ts.dt.year).all(), "Year mismatch"
    assert (df['month'] == ts.dt.month).all(), "Month mismatch"
    assert (df['day'] == ts.dt.day).all(), "Day mismatch"
    assert (df['hour'] == ts.dt.hour).all(), "Hour mismatch"
    assert (df['day_of_week'] == ts.dt.dayofweek).all(), "Day of week mismatch"
    assert (df['day_name'] == ts.dt.day_name()).all(), "Day name mismatch"
    assert (df['is_weekend'] == ts.dt.dayofweek.isin([5, 6]).astype(int)).all(), "Weekend flag mismatch"
    assert (df['quarter'] == ts.dt.quarter).all(), "Quarter mismatch"
