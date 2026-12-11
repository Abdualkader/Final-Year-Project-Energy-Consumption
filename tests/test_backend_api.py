"""
test_backend_api.py — Pytest HTTP API Endpoint Test Suite for EnerVision (Week 5)

Sends real HTTP requests to the Apache web server endpoints (http://localhost/enervision/)
to validate request routing, input parsing, JSON serialization, HTTP status codes,
and CRUD workflow over the wire.
"""

import os
import pytest
import requests

BASE_URL = os.environ.get("ENERVISION_API_BASE", "http://127.0.0.1:8000/backend/api")


def test_api_energy_index_all():
    """Test 1: GET /api/energy/index.php returns all 24 records."""
    url = f"{BASE_URL}/energy/index.php"
    resp = requests.get(url, timeout=5)
    assert resp.status_code == 200
    
    payload = resp.json()
    assert payload["success"] is True
    assert isinstance(payload["data"], list)
    assert len(payload["data"]) == 24
    
    first = payload["data"][0]
    assert first["building_id"] == "Hog_office_Betsy"
    assert first["meter_id"] == "electricity"
    assert first["year"] == 2016
    assert first["month"] == 1


def test_api_energy_summary_metrics():
    """Test 2: GET /api/energy/index.php?summary=1 returns authentic BDG2 metrics."""
    url = f"{BASE_URL}/energy/index.php?summary=1"
    resp = requests.get(url, timeout=5)
    assert resp.status_code == 200
    
    payload = resp.json()
    assert payload["success"] is True
    data = payload["data"]
    assert data["total_records"] == 24
    assert float(data["total_consumption_kwh"]) == 11475365.26
    assert float(data["min_consumption_kwh"]) == 202201.65
    assert float(data["max_consumption_kwh"]) == 1002230.32
    assert data["earliest_date"] == "2016-01-01"
    assert data["latest_date"] == "2017-12-01"


def test_api_energy_filtering_by_year_and_month():
    """Test 3: Query filtering by year and month."""
    # Filter by year 2016
    resp = requests.get(f"{BASE_URL}/energy/index.php?year=2016", timeout=5)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert len(data) == 12
    for r in data:
        assert r["year"] == 2016

    # Filter by month 7 (July)
    resp = requests.get(f"{BASE_URL}/energy/index.php?month=7", timeout=5)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert len(data) == 2  # July 2016 and July 2017


def test_api_energy_date_range_filter():
    """Test 4: Date range filtering (H1 2016)."""
    resp = requests.get(f"{BASE_URL}/energy/index.php?start_date=2016-01-01&end_date=2016-06-01", timeout=5)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert len(data) == 6


def test_api_energy_get_single():
    """Test 5: GET /api/energy/get.php?id=1 returns single record."""
    resp = requests.get(f"{BASE_URL}/energy/get.php?id=1", timeout=5)
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["success"] is True
    assert payload["data"]["id"] == 1
    assert payload["data"]["building_id"] == "Hog_office_Betsy"


def test_api_energy_get_non_existent():
    """Test 6: GET /api/energy/get.php?id=999999 returns 404."""
    resp = requests.get(f"{BASE_URL}/energy/get.php?id=999999", timeout=5)
    assert resp.status_code == 404
    payload = resp.json()
    assert payload["success"] is False
    assert "not found" in payload["message"].lower()


def test_api_energy_crud_workflow():
    """Test 7: Full CRUD cycle over HTTP (Create -> Update -> Delete)."""
    # 1. Create Record for 2019-01
    create_payload = {
        "building_id": "Hog_office_Betsy",
        "meter_id": "electricity",
        "year": 2019,
        "month": 1,
        "consumption_kwh": 435000.00,
        "mean_hourly_kwh": 584.67,
        "peak_demand_kwh": 920.00,
    }
    create_resp = requests.post(
        f"{BASE_URL}/energy/create.php",
        json=create_payload,
        headers={"Content-Type": "application/json"},
        timeout=5
    )
    assert create_resp.status_code == 201
    created_data = create_resp.json()["data"]
    rec_id = created_data["id"]
    assert rec_id is not None
    assert created_data["year"] == 2019

    # 2. Duplicate Creation should fail (422)
    dup_resp = requests.post(
        f"{BASE_URL}/energy/create.php",
        json=create_payload,
        headers={"Content-Type": "application/json"},
        timeout=5
    )
    assert dup_resp.status_code == 422
    assert dup_resp.json()["success"] is False

    # 3. Update Record
    update_payload = {
        "id": rec_id,
        "consumption_kwh": 448500.50,
        "peak_demand_kwh": 935.20,
    }
    update_resp = requests.post(
        f"{BASE_URL}/energy/update.php",
        json=update_payload,
        headers={"Content-Type": "application/json"},
        timeout=5
    )
    assert update_resp.status_code == 200
    updated_data = update_resp.json()["data"]
    assert float(updated_data["consumption_kwh"]) == 448500.50

    # 4. Delete Record
    delete_resp = requests.post(
        f"{BASE_URL}/energy/delete.php",
        json={"id": rec_id},
        headers={"Content-Type": "application/json"},
        timeout=5
    )
    assert delete_resp.status_code == 200
    assert delete_resp.json()["success"] is True

    # 5. Verify deletion
    verify_resp = requests.get(f"{BASE_URL}/energy/get.php?id={rec_id}", timeout=5)
    assert verify_resp.status_code == 404


def test_api_users_get_and_masking():
    """Test 8: GET /api/users/get.php masks password hashes."""
    resp = requests.get(f"{BASE_URL}/users/get.php", timeout=5)
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["success"] is True
    users = payload["data"]
    assert len(users) >= 2
    for u in users:
        assert "password" not in u
        assert "email" in u
        assert "role" in u


def test_api_users_validation_rejection():
    """Test 9: POST /api/users/create.php rejects invalid email format."""
    bad_payload = {
        "name": "Invalid User",
        "email": "not-valid-email",
        "password": "Short",
        "role": "user"
    }
    resp = requests.post(f"{BASE_URL}/users/create.php", json=bad_payload, timeout=5)
    assert resp.status_code == 422
    assert resp.json()["success"] is False
    assert len(resp.json()["errors"]) > 0


def test_api_predictions_index():
    """Test 10: GET /api/predictions/index.php returns 200 with list."""
    resp = requests.get(f"{BASE_URL}/predictions/index.php", timeout=5)
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["success"] is True
    assert isinstance(payload["data"], list)
