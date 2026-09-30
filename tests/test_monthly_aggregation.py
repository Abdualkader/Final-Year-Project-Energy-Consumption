"""
Unit & Integration Tests for Week 3 Monthly Energy Aggregation Pipeline
File: tests/test_monthly_aggregation.py
"""

import os
import pytest
import pandas as pd
import numpy as np


@pytest.fixture(scope="module")
def monthly_data():
    """Loads the processed monthly dataset."""
    monthly_path = 'data/processed/monthly_energy_consumption.csv'
    ml_path = 'data/processed/monthly_ml_features.csv'
    assert os.path.exists(monthly_path), f"Monthly dataset missing at {monthly_path}"
    assert os.path.exists(ml_path), f"ML dataset missing at {ml_path}"
    df_monthly = pd.read_csv(monthly_path)
    df_ml = pd.read_csv(ml_path)
    return df_monthly, df_ml


def test_monthly_record_count(monthly_data):
    """Verifies that exactly 24 monthly records are produced (12 months in 2016, 12 in 2017)."""
    df_monthly, df_ml = monthly_data
    assert len(df_monthly) == 24, f"Expected 24 monthly records, got {len(df_monthly)}"
    assert len(df_ml) == 24, f"Expected 24 ML feature records, got {len(df_ml)}"


def test_building_and_meter_identity(monthly_data):
    """Verifies building_id and meter_id strictly correspond to Hog_office_Betsy and electricity."""
    df_monthly, _ = monthly_data
    assert (df_monthly['building_id'] == 'Hog_office_Betsy').all()
    assert (df_monthly['meter_id'] == 'electricity').all()


def test_chronological_ordering(monthly_data):
    """Verifies chronological order from January 2016 to December 2017."""
    df_monthly, _ = monthly_data
    dates = pd.to_datetime(df_monthly['date'])
    assert dates.is_monotonic_increasing, "Monthly records are not strictly monotonic increasing"
    assert dates.min() == pd.Timestamp('2016-01-01')
    assert dates.max() == pd.Timestamp('2017-12-01')
    
    # Check sequential time index
    assert list(df_monthly['time_index']) == list(range(1, 25))


def test_no_duplicate_months(monthly_data):
    """Verifies no duplicate year-month combinations exist."""
    df_monthly, _ = monthly_data
    dup_count = df_monthly.duplicated(subset=['year', 'month']).sum()
    assert dup_count == 0, f"Found {dup_count} duplicate year-month rows"


def test_consumption_numeric_and_positive(monthly_data):
    """Verifies consumption_kwh is strictly numeric, positive, and realistic."""
    df_monthly, df_ml = monthly_data
    c = df_monthly['consumption_kwh']
    assert pd.api.types.is_numeric_dtype(c)
    assert (c > 0).all(), "Found non-positive monthly consumption"
    
    # Reasonable boundaries for a 23,000+ sqm commercial office
    assert c.min() > 150000.0, f"Minimum monthly consumption too low: {c.min()}"
    assert c.max() < 2000000.0, f"Maximum monthly consumption too high: {c.max()}"


def test_hours_sum_matches_raw_dataset(monthly_data):
    """Verifies the sum of hours across all months equals 17,544 hours."""
    df_monthly, _ = monthly_data
    total_hours = df_monthly['hours_count'].sum()
    assert total_hours == 17544, f"Expected 17,544 hours, got {total_hours}"
    
    # Check February 2016 (leap year 29 days * 24 = 696 hrs)
    feb_2016_hours = df_monthly[(df_monthly['year'] == 2016) & (df_monthly['month'] == 2)]['hours_count'].values[0]
    assert feb_2016_hours == 696, f"Expected 696 hours in Feb 2016, got {feb_2016_hours}"
    
    # Check February 2017 (28 days * 24 = 672 hrs)
    feb_2017_hours = df_monthly[(df_monthly['year'] == 2017) & (df_monthly['month'] == 2)]['hours_count'].values[0]
    assert feb_2017_hours == 672, f"Expected 672 hours in Feb 2017, got {feb_2017_hours}"


def test_ml_features_structure(monthly_data):
    """Verifies ML-ready dataset structure and cyclical encodings."""
    _, df_ml = monthly_data
    expected_cols = [
        'time_index', 'year', 'month', 'quarter', 'is_summer',
        'sin_month', 'cos_month', 'hours_in_month', 'consumption_kwh'
    ]
    assert list(df_ml.columns) == expected_cols
    assert (df_ml['sin_month'] >= -1.0).all() and (df_ml['sin_month'] <= 1.0).all()
    assert (df_ml['cos_month'] >= -1.0).all() and (df_ml['cos_month'] <= 1.0).all()
    assert df_ml.isna().sum().sum() == 0, "Null values found in ML features"
