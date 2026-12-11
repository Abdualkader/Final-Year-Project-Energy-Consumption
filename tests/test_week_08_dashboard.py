"""
test_week_08_dashboard.py — Test Suite for Week 8 Historical Energy Dashboard

Validates:
1. Backend Dashboard API (/backend/api/dashboard/index.php) returns 200 with authentic BDG2 metrics.
2. Summary statistics calculations (Total: 11,475,365.26 kWh, Mean: 478,140.22 kWh, Min: 202,201.65 kWh in Dec 2017, Max: 1,002,230.32 kWh in Jul 2016).
3. Chronological timeline generation for the historical line chart.
4. Multi-year monthly comparison matrix for seasonal analysis (2016 vs 2017).
5. Yearly filtering (2016 returns 12 records; 2017 returns 12 records).
6. Date range filtering and validation (start_date > end_date returns 422).
7. Frontend dashboard HTML structure, Chart.js 4.4 inclusion, canvas elements, accessibility attributes, and filter controls.
"""

import os
import pytest
import requests

API_BASE_URL = os.environ.get("ENERVISION_API_BASE", "http://127.0.0.1:8000/backend/api")
FRONTEND_BASE_URL = os.environ.get("ENERVISION_FRONTEND_BASE", "http://127.0.0.1:8000/frontend")


def test_dashboard_api_returns_authentic_metrics():
    """Test 1: Verify the default dashboard endpoint returns 24 records with authentic BDG2 figures."""
    url = f"{API_BASE_URL}/dashboard/index.php"
    resp = requests.get(url, timeout=5)
    assert resp.status_code == 200

    payload = resp.json()
    assert payload["success"] is True
    data = payload["data"]

    # Verify Summary Metrics
    summary = data["summary"]
    assert summary["total_records"] == 24
    assert float(summary["total_consumption_kwh"]) == 11475365.26
    assert float(summary["avg_consumption_kwh"]) == 478140.22
    assert float(summary["min_consumption_kwh"]) == 202201.65
    assert float(summary["max_consumption_kwh"]) == 1002230.32
    assert float(summary["highest_peak_demand_kw"]) == 2522.58
    assert summary["earliest_date"] == "2016-01-01"
    assert summary["latest_date"] == "2017-12-01"
    assert summary["building_id"] == "Hog_office_Betsy"
    assert summary["meter_id"] == "electricity"

    # Verify Min/Max specific record identification
    min_rec = summary["min_record"]
    assert min_rec is not None
    assert min_rec["year"] == 2017
    assert min_rec["month"] == 12
    assert "Dec 2017" in min_rec["month_label"]

    max_rec = summary["max_record"]
    assert max_rec is not None
    assert max_rec["year"] == 2016
    assert max_rec["month"] == 7
    assert "Jul 2016" in max_rec["month_label"]

    # Verify YoY percentage change (-7.76%)
    assert summary["yoy_change_percentage"] == -7.76


def test_dashboard_api_timeline_chronology():
    """Test 2: Verify timeline series is in strict chronological order from Jan 2016 to Dec 2017."""
    url = f"{API_BASE_URL}/dashboard/index.php"
    resp = requests.get(url, timeout=5)
    assert resp.status_code == 200

    data = resp.json()["data"]
    timeline = data["timeline"]
    assert len(timeline) == 24

    first = timeline[0]
    assert first["year"] == 2016
    assert first["month"] == 1
    assert first["record_date"] == "2016-01-01"
    assert first["month_label"] == "Jan 2016"

    last = timeline[23]
    assert last["year"] == 2017
    assert last["month"] == 12
    assert last["record_date"] == "2017-12-01"
    assert last["month_label"] == "Dec 2017"

    # Verify chronological monotonicity
    dates = [t["record_date"] for t in timeline]
    assert dates == sorted(dates)


def test_dashboard_api_monthly_comparison_matrix():
    """Test 3: Verify monthly comparison matrix structure for multi-year overlay (Jan-Dec)."""
    url = f"{API_BASE_URL}/dashboard/index.php"
    resp = requests.get(url, timeout=5)
    assert resp.status_code == 200

    data = resp.json()["data"]
    comp = data["monthly_comparison"]
    assert comp["months"] == ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    assert 2016 in comp["years"]
    assert 2017 in comp["years"]

    datasets = comp["datasets"]
    assert "2016" in datasets
    assert "2017" in datasets
    assert len(datasets["2016"]) == 12
    assert len(datasets["2017"]) == 12

    # In 2016 July (idx 6) was the highest summer peak (1002230.32)
    assert datasets["2016"][6] == 1002230.32
    # In 2017 December (idx 11) was the lowest trough (202201.65)
    assert datasets["2017"][11] == 202201.65


def test_dashboard_api_year_filter():
    """Test 4: Verify yearly filtering returns only records for the requested calendar year."""
    url_2016 = f"{API_BASE_URL}/dashboard/index.php?year=2016"
    resp_2016 = requests.get(url_2016, timeout=5)
    assert resp_2016.status_code == 200
    data_2016 = resp_2016.json()["data"]
    assert data_2016["summary"]["total_records"] == 12
    assert float(data_2016["summary"]["total_consumption_kwh"]) == 5969299.86
    assert all(r["year"] == 2016 for r in data_2016["records"])

    url_2017 = f"{API_BASE_URL}/dashboard/index.php?year=2017"
    resp_2017 = requests.get(url_2017, timeout=5)
    assert resp_2017.status_code == 200
    data_2017 = resp_2017.json()["data"]
    assert data_2017["summary"]["total_records"] == 12
    assert float(data_2017["summary"]["total_consumption_kwh"]) == 5506065.40
    assert all(r["year"] == 2017 for r in data_2017["records"])
    # 2017 YoY compared to 2016 is -7.76%
    assert data_2017["summary"]["yoy_change_percentage"] == -7.76


def test_dashboard_api_date_range_filter():
    """Test 5: Verify date-range filtering retrieves only records within the specified span."""
    url = f"{API_BASE_URL}/dashboard/index.php?start_date=2016-01-01&end_date=2016-06-01"
    resp = requests.get(url, timeout=5)
    assert resp.status_code == 200

    data = resp.json()["data"]
    assert data["summary"]["total_records"] == 6
    assert data["summary"]["earliest_date"] == "2016-01-01"
    assert data["summary"]["latest_date"] == "2016-06-01"
    assert len(data["timeline"]) == 6


def test_dashboard_api_validation_rejections():
    """Test 6: Verify validation rejections for invalid date spans and parameters."""
    # Start date later than end date
    inv_url = f"{API_BASE_URL}/dashboard/index.php?start_date=2017-06-01&end_date=2016-01-01"
    resp = requests.get(inv_url, timeout=5)
    assert resp.status_code == 422
    assert resp.json()["success"] is False

    # Incomplete date range (start only)
    inc_url = f"{API_BASE_URL}/dashboard/index.php?start_date=2016-01-01"
    resp = requests.get(inc_url, timeout=5)
    assert resp.status_code == 422
    assert resp.json()["success"] is False

    # Invalid year parameter
    inv_year = f"{API_BASE_URL}/dashboard/index.php?year=invalid_year"
    resp = requests.get(inv_year, timeout=5)
    assert resp.status_code == 422
    assert resp.json()["success"] is False


def test_dashboard_api_empty_result_state():
    """Test 7: Verify empty result handling returns zero-filled summary and empty series."""
    url = f"{API_BASE_URL}/dashboard/index.php?year=2025"
    resp = requests.get(url, timeout=5)
    assert resp.status_code == 200

    data = resp.json()["data"]
    assert data["summary"]["total_records"] == 0
    assert data["summary"]["total_consumption_kwh"] == 0.0
    assert data["summary"]["min_record"] is None
    assert data["summary"]["max_record"] is None
    assert len(data["timeline"]) == 0
    assert len(data["records"]) == 0


def test_dashboard_frontend_structure_and_assets():
    """Test 8: Verify dashboard.html contains all required UI components and Chart.js library."""
    url = f"{FRONTEND_BASE_URL}/pages/dashboard.html"
    resp = requests.get(url, timeout=5)
    assert resp.status_code == 200
    html = resp.text

    # Title and heading
    assert "<title>Dashboard — EnerVision</title>" in html or "Dashboard" in html
    assert "Historical Energy Dashboard" in html

    # Chart.js library inclusion
    assert "chart.umd.min.js" in html

    # Canvas elements for the two visualizations
    assert 'id="canvasHistoricalTrend"' in html
    assert 'id="canvasMonthlyComparison"' in html

    # KPI summary card containers
    assert 'id="statTotalKwh"' in html
    assert 'id="statAvgKwh"' in html
    assert 'id="statMaxKwh"' in html
    assert 'id="statMinKwh"' in html
    assert 'id="statRecordCount"' in html

    # Interactive filter controls
    assert 'id="dashFilterYear"' in html
    assert 'id="dashFilterStartDate"' in html
    assert 'id="dashFilterEndDate"' in html
    assert 'id="btnApplyFilter"' in html
    assert 'id="btnResetFilter"' in html

    # Historical data table
    assert 'id="dashHistoricalTableBody"' in html
    assert 'id="dashTableSearch"' in html

    # Accessibility attributes
    assert 'role="img"' in html
    assert 'aria-label' in html
    assert '<main id="mainContent"' in html
