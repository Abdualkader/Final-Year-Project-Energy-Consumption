"""
EnerVision — Week 11 HTTP API Prediction Test Suite
Module: tests.test_prediction_api

Validates REST API endpoints over HTTP:
1. POST /backend/api/predictions/index.php with action=generate (3-month horizon)
2. Idempotent upsert verification over HTTP (re-running does not produce duplicate rows)
3. GET /backend/api/predictions/index.php (retrieving list of predictions)
4. GET /backend/api/predictions/index.php?year=2018 (filtering predictions by year)
5. GET /backend/api/predictions/index.php?id={id} (retrieving prediction details)
6. Error handling for invalid parameters (422 Unprocessable Entity)
"""

import os
import requests
import pytest

BASE_URL = os.environ.get("ENERVISION_API_BASE", "http://127.0.0.1:8000/backend/api")
PREDICTIONS_URL = f"{BASE_URL}/predictions/index.php"


def test_http_prediction_generation():
    """Verify POST /predictions/index.php generates and persists 3-month forecast."""
    payload = {
        'action': 'generate',
        'year': 2018,
        'month': 1,
        'periods': 3,
        'notes': 'Automated HTTP Test Forecast'
    }
    resp = requests.post(PREDICTIONS_URL, json=payload, timeout=15)
    assert resp.status_code == 201, f"Expected 201, got {resp.status_code}: {resp.text}"

    data = resp.json()
    assert data['success'] is True
    res = data['data']
    assert res['generated_count'] == 3
    assert len(res['predictions']) == 3
    assert res['model_name'] == 'Harmonic Seasonal Linear Regression'
    assert res['model_version'] == '2.0.0'

    first_pred = res['predictions'][0]
    assert first_pred['prediction_date'] == '2018-01-01'
    assert first_pred['prediction_year'] == 2018
    assert first_pred['prediction_month'] == 1
    assert first_pred['predicted_consumption_kwh'] > 170000


def test_http_prediction_idempotency():
    """Verify re-running the exact same generation request does not duplicate records."""
    # Get record count before re-run
    get_before = requests.get(f"{PREDICTIONS_URL}?year=2018", timeout=5)
    assert get_before.status_code == 200
    count_before = len(get_before.json()['data'])

    payload = {
        'action': 'generate',
        'year': 2018,
        'month': 1,
        'periods': 3,
        'notes': 'Idempotency Re-run Check'
    }
    resp = requests.post(PREDICTIONS_URL, json=payload, timeout=15)
    assert resp.status_code == 201

    # Check total records for 2018 via GET - count must not increase
    get_resp = requests.get(f"{PREDICTIONS_URL}?year=2018", timeout=5)
    assert get_resp.status_code == 200
    records = get_resp.json()['data']
    assert len(records) == count_before, f"Expected count {count_before} to remain unchanged, got {len(records)}"


def test_http_prediction_details_by_id():
    """Verify GET /predictions/index.php?id={id} returns single record details."""
    # First get records to find an existing ID
    list_resp = requests.get(f"{PREDICTIONS_URL}?year=2018", timeout=5)
    records = list_resp.json()['data']
    assert len(records) > 0
    target_id = records[0]['id']

    detail_resp = requests.get(f"{PREDICTIONS_URL}?id={target_id}", timeout=5)
    assert detail_resp.status_code == 200
    detail = detail_resp.json()['data']

    assert detail['id'] == target_id
    assert detail['prediction_year'] == 2018
    assert 'comparison' in detail
    assert detail['comparison']['has_actual'] is False


def test_http_prediction_history_listing():
    """Verify GET /predictions/index.php?history=1 returns paginated history structure."""
    hist_resp = requests.get(f"{PREDICTIONS_URL}?history=1&limit=10", timeout=5)
    assert hist_resp.status_code == 200
    data = hist_resp.json()['data']

    assert 'total_records' in data
    assert 'records' in data
    assert isinstance(data['records'], list)
    assert data['total_records'] >= 3


def test_http_prediction_validation_rejection():
    """Verify POST with invalid month or out-of-bounds parameters returns 422."""
    bad_payload = {
        'action': 'generate',
        'year': 2018,
        'month': 14  # Invalid month
    }
    resp = requests.post(PREDICTIONS_URL, json=bad_payload, timeout=10)
    assert resp.status_code == 422
    data = resp.json()
    assert data['success'] is False

