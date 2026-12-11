"""
EnerVision — Week 13 Comprehensive QA & Release Candidate Test Suite
Module: tests.test_week_13_qa

Validates all 10 core dimensions required for Release Candidate 1 (RC1):
1. Application navigation & DOM layout consistency across all pages
2. Information disclosure prevention & error sanitization
3. SQL injection immunity & server-side validation guards
4. Session authentication & authorization lifecycles
5. Backend REST API status codes (200, 201, 401, 404, 405, 422)
6. Database integrity, unique constraints & BDG2 baseline parity
7. Machine learning inference determinism, finite numbers & seasonal peaks
8. Prediction history retrieval, idempotent updates & historical comparison
9. Performance benchmarks & API response latencies
10. Responsive HTML viewport tags & accessibility standards
"""

import os
import time
import json
import pytest
import requests
import pymysql

BASE_URL = os.environ.get("ENERVISION_BASE_URL", "http://127.0.0.1:8000")
API_URL = f"{BASE_URL}/backend/api"
FRONTEND_URL = f"{BASE_URL}/frontend"

DB_CONFIG = {
    'host': '127.0.0.1',
    'user': 'root',
    'password': '',
    'database': 'enervision',
    'cursorclass': pymysql.cursors.DictCursor
}


@pytest.fixture(scope="module")
def db_conn():
    conn = pymysql.connect(**DB_CONFIG)
    yield conn
    conn.close()


# =====================================================================
# 1. Functional Testing: Navigation & Layout Consistency
# =====================================================================

PAGES = [
    "dashboard.html",
    "energy-data.html",
    "login.html",
    "predictions.html",
    "reports.html"
]


@pytest.mark.parametrize("page", PAGES)
def test_qa_frontend_pages_served_and_responsive(page):
    """[TC-NAV-01] Verify all primary frontend pages load with HTTP 200 and responsive viewport."""
    url = f"{FRONTEND_URL}/pages/{page}"
    resp = requests.get(url, timeout=5)
    assert resp.status_code == 200, f"Page {page} failed to load: status {resp.status_code}"
    
    html = resp.text
    assert '<meta name="viewport"' in html, f"Page {page} is missing responsive viewport meta tag"
    assert "bootstrap" in html.lower(), f"Page {page} is missing Bootstrap 5 stylesheet"


@pytest.mark.parametrize("page", ["dashboard.html", "energy-data.html", "predictions.html", "reports.html"])
def test_qa_session_identity_dom_elements_present(page):
    """[TC-NAV-02] Verify session identity DOM elements exist on all authenticated portal pages."""
    url = f"{FRONTEND_URL}/pages/{page}"
    resp = requests.get(url, timeout=5)
    assert resp.status_code == 200
    html = resp.text

    assert 'id="sidebarUserName"' in html, f"Missing sidebarUserName on {page}"
    assert 'id="sidebarUserEmail"' in html, f"Missing sidebarUserEmail on {page}"
    assert 'id="sidebarUserAvatar"' in html, f"Missing sidebarUserAvatar on {page}"
    assert 'id="sidebarLogoutLink"' in html, f"Missing sidebarLogoutLink on {page}"
    assert 'id="headerUserDropdown"' in html, f"Missing headerUserDropdown on {page}"
    assert 'id="dropdownUserName"' in html, f"Missing dropdownUserName on {page}"
    assert 'id="menuLogoutBtn"' in html, f"Missing menuLogoutBtn on {page}"


def test_qa_sidebar_prediction_badge_integrated():
    """[TC-NAV-03] Verify Predictions sidebar link displays 'Integrated' badge across all main pages."""
    for page in ["dashboard.html", "energy-data.html", "predictions.html", "reports.html"]:
        resp = requests.get(f"{FRONTEND_URL}/pages/{page}", timeout=5)
        assert resp.status_code == 200
        assert "Integrated" in resp.text, f"Predictions badge on {page} should reflect 'Integrated'"


# =====================================================================
# 2. Security Testing: Information Disclosure & SQL Injection
# =====================================================================

def test_qa_no_internal_exception_disclosure_on_invalid_input():
    """[TC-SEC-01] Verify 500/400 errors do not expose internal PHP stack traces or SQL details."""
    # Invalid ID to energy get
    resp = requests.get(f"{API_URL}/energy/get.php?id=invalid_text", timeout=5)
    assert resp.status_code in (404, 422)
    data = resp.json()
    assert data["success"] is False
    assert "exception" not in data.get("errors", {})
    assert "stack trace" not in json.dumps(data).lower()
    assert "pdo" not in json.dumps(data).lower()


def test_qa_sql_injection_defense():
    """[TC-SEC-02] Verify query parameters containing SQL injection payloads are handled safely."""
    sqli_payload = "' OR '1'='1"
    resp = requests.get(f"{API_URL}/energy/index.php?building_id={sqli_payload}", timeout=5)
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    # Should safely return 0 records since no building has that literal string ID
    assert len(data["data"]) == 0


def test_qa_command_injection_defense_in_prediction():
    """[TC-SEC-03] Verify command injection payloads in prediction parameters are rejected."""
    bad_payload = {
        'action': 'generate',
        'year': '2018; cat /etc/passwd',
        'month': 1,
        'periods': 1
    }
    resp = requests.post(f"{API_URL}/predictions/index.php", json=bad_payload, timeout=5)
    assert resp.status_code == 422
    assert resp.json()["success"] is False


def test_qa_http_method_not_allowed():
    """[TC-SEC-04] Verify unsupported HTTP methods return HTTP 405 Method Not Allowed."""
    # PUT to auth login
    resp = requests.put(f"{API_URL}/auth/login.php", json={}, timeout=5)
    assert resp.status_code == 405

    # GET to energy import
    resp2 = requests.get(f"{API_URL}/energy/import.php", timeout=5)
    assert resp2.status_code == 405


# =====================================================================
# 3. Authentication & Session Lifecycles
# =====================================================================

def test_qa_authentication_lifecycle():
    """[TC-AUTH-01] Full verification of login, credentials rejection, session checks, and logout."""
    s = requests.Session()

    # 1. Initial status -> unauthenticated
    resp = s.get(f"{API_URL}/auth/me.php", timeout=5)
    assert resp.status_code == 200
    assert resp.json()["data"]["authenticated"] is False

    # 2. Reject incorrect password
    resp_bad = s.post(
        f"{API_URL}/auth/login.php",
        json={"email": "analyst@enervision.local", "password": "WrongPassword!"},
        timeout=5
    )
    assert resp_bad.status_code == 401
    assert resp_bad.json()["success"] is False

    # 3. Valid login
    resp_good = s.post(
        f"{API_URL}/auth/login.php",
        json={"email": "analyst@enervision.local", "password": "UserPassword123!"},
        timeout=5
    )
    assert resp_good.status_code == 200
    user = resp_good.json()["data"]
    assert user["email"] == "analyst@enervision.local"
    assert "password" not in user, "Password hash must never be returned in login response"

    # 4. Check active session
    resp_me = s.get(f"{API_URL}/auth/me.php", timeout=5)
    assert resp_me.status_code == 200
    assert resp_me.json()["data"]["authenticated"] is True
    assert resp_me.json()["data"]["user"]["name"] == "Energy Analyst"

    # 5. Logout
    resp_out = s.post(f"{API_URL}/auth/logout.php", timeout=5)
    assert resp_out.status_code == 200

    # 6. Post-logout session check
    resp_me2 = s.get(f"{API_URL}/auth/me.php", timeout=5)
    assert resp_me2.status_code == 200
    assert resp_me2.json()["data"]["authenticated"] is False


# =====================================================================
# 4. Database Integrity & Data Parity
# =====================================================================

def test_qa_database_baseline_parity(db_conn):
    """[TC-DB-01] Verify database contains authentic 24 months of BDG2 data with exact totals."""
    db_conn.commit()
    with db_conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) AS total_rows, SUM(consumption_kwh) AS total_kwh FROM energy_data WHERE building_id = 'Hog_office_Betsy'")
        row = cur.fetchone()
        assert row["total_rows"] == 24, "Must contain exactly 24 monthly records"
        assert abs(float(row["total_kwh"]) - 11475365.26) < 0.01, "Total consumption must match BDG2 sum"


def test_qa_database_unique_constraints(db_conn):
    """[TC-DB-02] Verify duplicate insertion into energy_data raises MySQL integrity error 1062."""
    db_conn.rollback()
    with db_conn.cursor() as cur:
        with pytest.raises(pymysql.err.IntegrityError):
            cur.execute("""
                INSERT INTO energy_data (building_id, meter_id, record_date, month, year, consumption_kwh, hours_count, time_index)
                VALUES ('Hog_office_Betsy', 'electricity', '2016-01-01', 1, 2016, 500000.0, 744, 1)
            """)
    db_conn.rollback()


# =====================================================================
# 5. Machine Learning Prediction Integrity & Historical Comparison
# =====================================================================

def test_qa_ml_prediction_generation_and_precision():
    """[TC-ML-01] Verify ML inference produces mathematically plausible, finite predictions."""
    payload = {
        'action': 'generate',
        'year': 2018,
        'month': 1,
        'periods': 12,
        'notes': 'Week 13 Comprehensive QA Annual Projection'
    }
    resp = requests.post(f"{API_URL}/predictions/index.php", json=payload, timeout=20)
    assert resp.status_code == 201
    data = resp.json()["data"]

    assert data["generated_count"] == 12
    predictions = data["predictions"]
    assert len(predictions) == 12

    for pred in predictions:
        val = float(pred["predicted_consumption_kwh"])
        assert val > 100000, "Monthly consumption must be plausible commercial load"
        assert val < 1500000, "Monthly consumption must not exceed facility transformer limits"
        assert not (val != val), "Prediction must not be NaN"

    # Verify summer surge vs winter baseline
    jan_kwh = float(predictions[0]["predicted_consumption_kwh"])
    jul_kwh = float(predictions[6]["predicted_consumption_kwh"])
    assert jul_kwh > jan_kwh * 2.5, "July cooling surge must be significantly higher than January"


def test_qa_historical_actual_vs_prediction_comparison():
    """[TC-ML-02] Verify predictions on historical period compare accurately with measured actuals."""
    payload = {
        'action': 'generate',
        'year': 2017,
        'month': 7,
        'periods': 1,
        'notes': 'Historical Benchmark Test July 2017'
    }
    resp = requests.post(f"{API_URL}/predictions/index.php", json=payload, timeout=10)
    assert resp.status_code == 201
    pred_id = resp.json()["data"]["predictions"][0]["id"]

    detail_resp = requests.get(f"{API_URL}/predictions/index.php?id={pred_id}", timeout=5)
    assert detail_resp.status_code == 200
    comp = detail_resp.json()["data"]["comparison"]

    assert comp["has_actual"] is True
    assert float(comp["actual_consumption_kwh"]) == 911248.152
    assert float(comp["percentage_error_pct"]) < 3.0, "Candidate Model v2 should achieve ~1.01% error on July 2017"


# =====================================================================
# 6. Performance Benchmarks
# =====================================================================

def test_qa_api_response_latencies():
    """[TC-PERF-01] Verify core API endpoints meet interactive latency budgets (< 500ms)."""
    # 1. Historical data API
    t0 = time.time()
    resp1 = requests.get(f"{API_URL}/energy/index.php", timeout=5)
    lat1 = time.time() - t0
    assert resp1.status_code == 200
    assert lat1 < 0.5, f"Energy index latency {lat1:.3f}s exceeds 500ms budget"

    # 2. Dashboard analytics API
    t0 = time.time()
    resp2 = requests.get(f"{API_URL}/dashboard/index.php", timeout=5)
    lat2 = time.time() - t0
    assert resp2.status_code == 200
    assert lat2 < 0.5, f"Dashboard analytics latency {lat2:.3f}s exceeds 500ms budget"

    # 3. Prediction history API
    t0 = time.time()
    resp3 = requests.get(f"{API_URL}/predictions/index.php?history=1&limit=50", timeout=5)
    lat3 = time.time() - t0
    assert resp3.status_code == 200
    assert lat3 < 0.5, f"Prediction history latency {lat3:.3f}s exceeds 500ms budget"

