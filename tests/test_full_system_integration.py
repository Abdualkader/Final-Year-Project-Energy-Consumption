"""
EnerVision — Week 12 Full System Integration Test Suite
Module: tests.test_full_system_integration

Validates end-to-end integration across all four system layers:
1. Data Layer: MySQL relational integrity, authentic BDG2 records, and prediction persistence
2. Application Layer: PHP PDO services, authentication sessions, and Python ML bridge
3. ML Pipeline Layer: Standalone inference service, harmonic candidate model v2, and parameter checks
4. Presentation Layer: REST API HTTP endpoints, JSON serialization, and frontend asset delivery
"""

import os
import requests
import pytest
import pymysql

BASE_URL = os.environ.get("ENERVISION_API_BASE", "http://127.0.0.1:8000")
API_URL = f"{BASE_URL}/backend/api"
FRONTEND_URL = f"{BASE_URL}/frontend"


@pytest.fixture(scope="module")
def db_conn():
    """Provides a direct MySQL database connection for relational verification."""
    conn = pymysql.connect(
        host='127.0.0.1',
        port=3306,
        user='root',
        password='',
        database='enervision',
        cursorclass=pymysql.cursors.DictCursor
    )
    yield conn
    conn.close()


@pytest.fixture(scope="module")
def auth_session():
    """Provides an authenticated requests.Session for protected/session-aware tests."""
    s = requests.Session()
    login_resp = s.post(
        f"{API_URL}/auth/login.php",
        json={"email": "admin@enervision.local", "password": "AdminPassword123!"},
        timeout=10
    )
    assert login_resp.status_code == 200
    yield s
    s.post(f"{API_URL}/auth/logout.php", timeout=5)


# =====================================================================
# 1. Historical Data Flow & Database Consistency
# =====================================================================

def test_historical_energy_data_flow(db_conn):
    """Verify historical energy records in MySQL match API outputs and BDG2 baseline."""
    # 1. Direct DB verification
    with db_conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) as cnt, SUM(consumption_kwh) as total FROM energy_data")
        db_stat = cur.fetchone()
        assert db_stat['cnt'] == 24, "Database must hold exactly 24 monthly records"
        assert round(float(db_stat['total']), 2) == 11475365.26, "Total consumption must equal authentic BDG2 sum"

    # 2. API retrieval verification
    resp = requests.get(f"{API_URL}/energy/index.php", timeout=5)
    assert resp.status_code == 200
    data = resp.json()
    assert data['success'] is True
    assert len(data['data']) == 24

    # 3. Summary metrics endpoint
    sum_resp = requests.get(f"{API_URL}/energy/index.php?summary=1", timeout=5)
    assert sum_resp.status_code == 200
    summary = sum_resp.json()['data']
    assert summary['total_records'] == 24
    assert float(summary['total_consumption_kwh']) == 11475365.26
    assert summary['earliest_date'] == '2016-01-01'
    assert summary['latest_date'] == '2017-12-01'


def test_dashboard_analytics_integration():
    """Verify dashboard analytics endpoint returns all structures for Chart.js and KPIs."""
    resp = requests.get(f"{API_URL}/dashboard/index.php", timeout=5)
    assert resp.status_code == 200
    data = resp.json()
    assert data['success'] is True
    analytics = data['data']

    assert 'summary' in analytics
    assert 'timeline' in analytics
    assert 'monthly_comparison' in analytics
    assert 'available_years' in analytics

    assert len(analytics['timeline']) == 24
    assert analytics['available_years'] == [2016, 2017]
    assert analytics['summary']['min_record']['month'] == 12
    assert analytics['summary']['max_record']['month'] == 7


# =====================================================================
# 2. Prediction Generation & Persistence Flow
# =====================================================================

def test_prediction_generation_end_to_end(db_conn):
    """Verify end-to-end flow: Frontend request -> PHP bridge -> Python ML -> MySQL persistence."""
    payload = {
        'action': 'generate',
        'year': 2018,
        'month': 1,
        'periods': 6,
        'notes': 'End-to-End System Integration Test (H1 2018)'
    }
    resp = requests.post(f"{API_URL}/predictions/index.php", json=payload, timeout=15)
    assert resp.status_code == 201
    res = resp.json()['data']

    assert res['generated_count'] == 6
    assert res['model_name'] == 'Harmonic Seasonal Linear Regression'
    assert res['model_version'] == '2.0.0'
    assert len(res['predictions']) == 6

    # Verify first month (Jan 2018)
    first_pred = res['predictions'][0]
    assert first_pred['prediction_date'] == '2018-01-01'
    assert first_pred['prediction_year'] == 2018
    assert first_pred['prediction_month'] == 1
    assert 170000 <= float(first_pred['predicted_consumption_kwh']) <= 200000

    # Verify June 2018 cooling surge
    june_pred = res['predictions'][5]
    assert june_pred['prediction_month'] == 6
    assert float(june_pred['predicted_consumption_kwh']) > 800000

    # Verify relational database persistence (commit to refresh snapshot under REPEATABLE READ)
    db_conn.commit()
    with db_conn.cursor() as cur:
        cur.execute(
            "SELECT COUNT(*) as cnt FROM predictions WHERE prediction_year = 2018 AND prediction_month BETWEEN 1 AND 6"
        )
        assert cur.fetchone()['cnt'] == 6, "All 6 predictions must be stored in MySQL predictions table"


def test_prediction_idempotency_end_to_end(db_conn):
    """Verify re-running the exact same prediction request updates in-place without duplicating rows."""
    payload = {
        'action': 'generate',
        'year': 2018,
        'month': 1,
        'periods': 6,
        'notes': 'Idempotency Re-run Verification'
    }

    # Fetch IDs before re-run
    db_conn.commit()
    with db_conn.cursor() as cur:
        cur.execute("SELECT id FROM predictions WHERE prediction_year = 2018 ORDER BY prediction_month ASC")
        initial_ids = [r['id'] for r in cur.fetchall()]

    # Re-run identical request
    resp = requests.post(f"{API_URL}/predictions/index.php", json=payload, timeout=15)
    assert resp.status_code == 201

    # Check IDs after re-run
    db_conn.commit()
    with db_conn.cursor() as cur:
        cur.execute("SELECT id FROM predictions WHERE prediction_year = 2018 ORDER BY prediction_month ASC")
        after_ids = [r['id'] for r in cur.fetchall()]

    assert initial_ids == after_ids, "Existing primary keys must be preserved (in-place upsert, zero duplicates)"


def test_prediction_history_and_details_query():
    """Verify retrieval of saved prediction history and single-record detail inspection."""
    # 1. Retrieve history
    hist_resp = requests.get(f"{API_URL}/predictions/index.php?history=1&limit=50", timeout=5)
    assert hist_resp.status_code == 200
    hist_data = hist_resp.json()['data']
    assert hist_data['total_records'] >= 6
    assert len(hist_data['records']) >= 6

    # 2. Inspect individual record by ID
    target_id = hist_data['records'][0]['id']
    detail_resp = requests.get(f"{API_URL}/predictions/index.php?id={target_id}", timeout=5)
    assert detail_resp.status_code == 200
    detail = detail_resp.json()['data']
    assert detail['id'] == target_id
    assert 'predicted_consumption_kwh' in detail
    assert 'comparison' in detail


def test_historical_comparison_accuracy():
    """Verify prediction for past date compares accurately against authentic BDG2 meter reading."""
    payload = {
        'action': 'generate',
        'year': 2017,
        'month': 7,
        'periods': 1,
        'notes': 'Comparison Benchmark Test (July 2017)'
    }
    resp = requests.post(f"{API_URL}/predictions/index.php", json=payload, timeout=15)
    assert resp.status_code == 201
    pred_id = resp.json()['data']['predictions'][0]['id']

    # Retrieve details
    detail_resp = requests.get(f"{API_URL}/predictions/index.php?id={pred_id}", timeout=5)
    assert detail_resp.status_code == 200
    comp = detail_resp.json()['data']['comparison']

    assert comp['has_actual'] is True
    assert float(comp['actual_consumption_kwh']) == 911248.152
    assert float(comp['percentage_error_pct']) < 5.0, "Empirical error should be around ~1.01%"


# =====================================================================
# 3. Input Validation & Error Handling
# =====================================================================

def test_unsupported_horizon_rejection():
    """Verify horizons > 12 months are rejected with 422 to protect uncertainty bounds."""
    bad_payload = {
        'action': 'generate',
        'year': 2018,
        'month': 1,
        'periods': 15
    }
    resp = requests.post(f"{API_URL}/predictions/index.php", json=bad_payload, timeout=10)
    assert resp.status_code == 422
    assert resp.json()['success'] is False


def test_invalid_date_parameters_rejection():
    """Verify invalid month and missing year return 422 Unprocessable Entity."""
    # Invalid month
    resp1 = requests.post(
        f"{API_URL}/predictions/index.php",
        json={'action': 'generate', 'year': 2018, 'month': 13},
        timeout=10
    )
    assert resp1.status_code == 422

    # Missing parameters
    resp2 = requests.post(
        f"{API_URL}/predictions/index.php",
        json={'action': 'generate'},
        timeout=10
    )
    assert resp2.status_code == 422


def test_nonexistent_prediction_id_404():
    """Verify querying non-existent prediction record ID returns HTTP 404."""
    resp = requests.get(f"{API_URL}/predictions/index.php?id=999999", timeout=5)
    assert resp.status_code == 404
    assert resp.json()['success'] is False


# =====================================================================
# 4. Authentication & Session Security Flow
# =====================================================================

def test_authentication_workflow():
    """Verify full login -> session check -> logout -> unauthenticated check workflow."""
    s = requests.Session()

    # 1. Initially unauthenticated
    me_init = s.get(f"{API_URL}/auth/me.php", timeout=5)
    assert me_init.status_code == 200
    assert me_init.json()['data']['authenticated'] is False

    # 2. Reject invalid password
    bad_login = s.post(
        f"{API_URL}/auth/login.php",
        json={"email": "admin@enervision.local", "password": "WrongPassword123!"},
        timeout=5
    )
    assert bad_login.status_code == 401
    assert bad_login.json()['success'] is False

    # 3. Successful login
    good_login = s.post(
        f"{API_URL}/auth/login.php",
        json={"email": "admin@enervision.local", "password": "AdminPassword123!"},
        timeout=5
    )
    assert good_login.status_code == 200
    user_data = good_login.json()['data']
    assert user_data['email'] == 'admin@enervision.local'
    assert user_data['role'] == 'admin'

    # 4. Check active session
    me_auth = s.get(f"{API_URL}/auth/me.php", timeout=5)
    assert me_auth.status_code == 200
    assert me_auth.json()['data']['authenticated'] is True
    assert me_auth.json()['data']['user']['email'] == 'admin@enervision.local'

    # 5. Logout
    logout_resp = s.post(f"{API_URL}/auth/logout.php", timeout=5)
    assert logout_resp.status_code == 200

    # 6. Check unauthenticated post-logout
    me_post = s.get(f"{API_URL}/auth/me.php", timeout=5)
    assert me_post.status_code == 200
    assert me_post.json()['data']['authenticated'] is False


# =====================================================================
# 5. Frontend View Templates & Client Modules Delivery
# =====================================================================

@pytest.mark.parametrize("page", [
    "dashboard.html",
    "energy-data.html",
    "predictions.html",
    "reports.html",
    "login.html"
])
def test_frontend_pages_http_status(page):
    """Verify all frontend HTML pages are served successfully over HTTP."""
    resp = requests.get(f"{FRONTEND_URL}/pages/{page}", timeout=5)
    assert resp.status_code == 200
    assert "EnerVision" in resp.text
    assert "<!DOCTYPE html>" in resp.text or "<!doctype html>" in resp.text.lower()


@pytest.mark.parametrize("script", [
    "api.js",
    "app.js",
    "dashboard.js",
    "energy-data.js",
    "predictions.js"
])
def test_frontend_scripts_http_status(script):
    """Verify all frontend JavaScript modules are served successfully over HTTP."""
    resp = requests.get(f"{FRONTEND_URL}/js/{script}", timeout=5)
    assert resp.status_code == 200
    assert len(resp.text) > 100
