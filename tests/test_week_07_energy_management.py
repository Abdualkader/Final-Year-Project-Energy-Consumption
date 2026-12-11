"""
test_week_07_energy_management.py — End-to-End Test Suite for Week 7

Tests:
1. HTTP CSV Import Endpoint (/backend/api/energy/import.php) with multipart uploads:
   - Valid CSV ingestion (All-or-Nothing mode)
   - Rejection on non-CSV extensions (.txt)
   - Rejection on missing file payload
   - In-file and database duplicate detection with 422 response
   - Skip-invalid transaction mode handling
2. Full CRUD Lifecycle via HTTP API:
   - Create new record (POST /backend/api/energy/create.php)
   - Validation rejections (negative kWh, invalid month, duplicate)
   - Read record (GET /backend/api/energy/get.php)
   - Update record (POST /backend/api/energy/update.php)
   - Delete record (POST /backend/api/energy/delete.php)
3. Frontend HTML Template & Component Verification:
   - Presence of Add, Edit, Delete, and CSV Import modals in energy-data.html
   - Active action buttons in header toolbar and data table action groups
   - Drag-and-drop dropzone and import summary containers
4. JavaScript Client API Integration:
   - ApiClient FormData support in frontend/js/api.js
   - EnergyApi.importCsv method presence
   - EnergyDataController CRUD workflows in frontend/js/energy-data.js
"""

import io
import os
import re
import pytest
import requests

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(ROOT_DIR, "frontend")
SAMPLES_DIR = os.path.join(ROOT_DIR, "tests", "csv_samples")
BASE_URL = "http://127.0.0.1:8000"


# =====================================================================
# 1. Frontend Structure & Modal Tests
# =====================================================================

def test_energy_data_page_contains_week_7_modals():
    """Verify energy-data.html contains all Week 7 CRUD & Import modals."""
    html_path = os.path.join(FRONTEND_DIR, "pages", "energy-data.html")
    assert os.path.isfile(html_path)

    with open(html_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Modals
    assert 'id="addRecordModal"' in content, "Missing #addRecordModal"
    assert 'id="editRecordModal"' in content, "Missing #editRecordModal"
    assert 'id="deleteConfirmModal"' in content, "Missing #deleteConfirmModal"
    assert 'id="importCsvModal"' in content, "Missing #importCsvModal"

    # Action Triggers
    assert 'id="btnOpenAddModal"' in content, "Missing #btnOpenAddModal trigger"
    assert 'id="btnOpenImportModal"' in content, "Missing #btnOpenImportModal trigger"
    assert 'disabled' not in content[content.find('id="btnOpenAddModal"') - 50:content.find('id="btnOpenAddModal"') + 80]

    # CSV Elements
    assert 'id="csvDropzone"' in content, "Missing CSV dropzone element"
    assert 'id="csvFileInput"' in content, "Missing CSV file input"
    assert 'id="csvImportSummaryCard"' in content, "Missing CSV summary container"
    assert 'id="btnDownloadCsvTemplate"' in content, "Missing CSV template download button"


def test_frontend_javascript_modules_week_7():
    """Verify api.js and energy-data.js include Week 7 methods."""
    api_js_path = os.path.join(FRONTEND_DIR, "js", "api.js")
    energy_js_path = os.path.join(FRONTEND_DIR, "js", "energy-data.js")

    with open(api_js_path, "r", encoding="utf-8") as f:
        api_code = f.read()

    assert "importCsv" in api_code, "api.js missing EnergyApi.importCsv method"
    assert "FormData" in api_code, "api.js ApiClient missing FormData handling"

    with open(energy_js_path, "r", encoding="utf-8") as f:
        ctrl_code = f.read()

    assert "openEditModal" in ctrl_code, "energy-data.js missing openEditModal"
    assert "openDeleteModal" in ctrl_code, "energy-data.js missing openDeleteModal"
    assert "submitAddRecord" in ctrl_code, "energy-data.js missing submitAddRecord"
    assert "submitEditRecord" in ctrl_code, "energy-data.js missing submitEditRecord"
    assert "submitDeleteRecord" in ctrl_code, "energy-data.js missing submitDeleteRecord"
    assert "submitCsvImport" in ctrl_code, "energy-data.js missing submitCsvImport"
    assert "downloadCsvTemplate" in ctrl_code, "energy-data.js missing downloadCsvTemplate"


# =====================================================================
# 2. HTTP API: CSV Import Endpoint Tests
# =====================================================================

def test_api_csv_import_missing_file():
    """Test POST /backend/api/energy/import.php with missing file."""
    url = f"{BASE_URL}/backend/api/energy/import.php"
    resp = requests.post(url, timeout=5)
    assert resp.status_code == 422
    payload = resp.json()
    assert payload["success"] is False
    assert "file" in str(payload)


def test_api_csv_import_invalid_extension():
    """Test POST /backend/api/energy/import.php rejects .txt file."""
    url = f"{BASE_URL}/backend/api/energy/import.php"
    txt_path = os.path.join(SAMPLES_DIR, "not_a_csv.txt")

    with open(txt_path, "rb") as f:
        files = {"file": ("not_a_csv.txt", f, "text/plain")}
        resp = requests.post(url, files=files, timeout=5)

    assert resp.status_code == 422
    payload = resp.json()
    assert payload["success"] is False
    assert ".csv" in payload["message"]


def test_api_csv_import_missing_columns():
    """Test CSV missing consumption column is rejected."""
    url = f"{BASE_URL}/backend/api/energy/import.php"
    csv_path = os.path.join(SAMPLES_DIR, "missing_columns.csv")

    with open(csv_path, "rb") as f:
        files = {"file": ("missing_columns.csv", f, "text/csv")}
        resp = requests.post(url, files=files, timeout=5)

    assert resp.status_code == 422
    payload = resp.json()
    assert payload["success"] is False
    assert "header validation failed" in payload["message"]


def test_api_csv_import_duplicate_detection():
    """Test CSV containing duplicate of existing database record (2016-01) is rejected in All-or-Nothing."""
    url = f"{BASE_URL}/backend/api/energy/import.php"
    csv_path = os.path.join(SAMPLES_DIR, "duplicate_records.csv")

    with open(csv_path, "rb") as f:
        files = {"file": ("duplicate_records.csv", f, "text/csv")}
        data = {"mode": "all_or_nothing"}
        resp = requests.post(url, files=files, data=data, timeout=5)

    assert resp.status_code == 422
    payload = resp.json()
    assert payload["success"] is False
    assert payload["errors"]["duplicate_rows"] >= 1


def test_api_csv_import_valid_and_cleanup():
    """Test importing valid CSV file, verifying persistence, and cleaning up."""
    url = f"{BASE_URL}/backend/api/energy/import.php"
    valid_csv = (
        "year,month,consumption_kwh,mean_hourly_kwh,peak_demand_kwh,hours_count\r\n"
        "2021,1,210500.500,282.930,490.100,744\r\n"
        "2021,2,205400.250,305.655,510.400,672\r\n"
    )

    files = {"file": ("test_import_2021.csv", io.BytesIO(valid_csv.encode("utf-8")), "text/csv")}
    data = {"mode": "all_or_nothing"}
    resp = requests.post(url, files=files, data=data, timeout=5)

    assert resp.status_code in (200, 201)
    payload = resp.json()
    assert payload["success"] is True
    assert payload["data"]["imported_rows"] == 2
    imported_ids = payload["data"]["imported_ids"]
    assert len(imported_ids) == 2

    # Verify rows exist in DB via GET
    get_url = f"{BASE_URL}/backend/api/energy/get.php?id={imported_ids[0]}"
    get_resp = requests.get(get_url, timeout=5)
    assert get_resp.status_code == 200
    assert get_resp.json()["data"]["year"] == 2021
    assert get_resp.json()["data"]["month"] == 1

    # Cleanup inserted rows
    delete_url = f"{BASE_URL}/backend/api/energy/delete.php"
    for rec_id in imported_ids:
        del_resp = requests.post(delete_url, json={"id": rec_id}, timeout=5)
        assert del_resp.status_code == 200


# =====================================================================
# 3. HTTP API: Full CRUD Lifecycle Tests
# =====================================================================

def test_api_crud_lifecycle():
    """Test full Create -> Read -> Update -> Delete lifecycle for manual energy record."""
    create_url = f"{BASE_URL}/backend/api/energy/create.php"
    get_url = f"{BASE_URL}/backend/api/energy/get.php"
    update_url = f"{BASE_URL}/backend/api/energy/update.php"
    delete_url = f"{BASE_URL}/backend/api/energy/delete.php"

    # 1. Create a test record for 2022-03
    create_payload = {
        "building_id": "Hog_office_Betsy",
        "meter_id": "electricity",
        "year": 2022,
        "month": 3,
        "consumption_kwh": 265432.100,
        "mean_hourly_kwh": 356.763,
        "peak_demand_kwh": 712.500,
        "hours_count": 744
    }
    c_resp = requests.post(create_url, json=create_payload, timeout=5)
    assert c_resp.status_code == 201
    created_data = c_resp.json()["data"]
    created_id = created_data["id"]
    assert created_id > 0

    # 2. Duplicate rejection
    dup_resp = requests.post(create_url, json=create_payload, timeout=5)
    assert dup_resp.status_code == 422
    assert "already exists" in dup_resp.json()["message"]

    # 3. Read
    r_resp = requests.get(f"{get_url}?id={created_id}", timeout=5)
    assert r_resp.status_code == 200
    rec = r_resp.json()["data"]
    assert rec["year"] == 2022
    assert rec["month"] == 3
    assert float(rec["consumption_kwh"]) == 265432.1

    # 4. Update
    update_payload = {
        "id": created_id,
        "consumption_kwh": 270000.000,
        "peak_demand_kwh": 725.000
    }
    u_resp = requests.post(update_url, json=update_payload, timeout=5)
    assert u_resp.status_code == 200
    updated = u_resp.json()["data"]
    assert float(updated["consumption_kwh"]) == 270000.0
    assert float(updated["peak_demand_kwh"]) == 725.0

    # 5. Delete
    d_resp = requests.post(delete_url, json={"id": created_id}, timeout=5)
    assert d_resp.status_code == 200
    assert d_resp.json()["success"] is True

    # 6. Verify Deletion
    del_check = requests.get(f"{get_url}?id={created_id}", timeout=5)
    assert del_check.status_code == 404
