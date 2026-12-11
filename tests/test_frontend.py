"""
test_frontend.py — Frontend Foundation & Layout Verification Suite for EnerVision (Week 6)

Validates:
1. Presence and structural integrity of all frontend HTML view templates.
2. Semantic HTML elements, accessibility skip links, headers, sidebars, and modals.
3. CSS design system tokens, responsive utilities, and reusable component classes.
4. JavaScript modules (api.js, app.js, dashboard.js, energy-data.js) syntax and logic.
5. End-to-end HTTP asset availability against the active local PHP web server.
6. Integration between frontend API client contracts and backend JSON payloads.
"""

import os
import re
import pytest
import requests

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(ROOT_DIR, "frontend")
BASE_URL = "http://127.0.0.1:8000"


# =====================================================================
# 1. File Existence & Integrity Tests
# =====================================================================

def test_frontend_directory_structure():
    """Verify essential directories and files exist in frontend."""
    expected_files = [
        os.path.join(FRONTEND_DIR, "index.html"),
        os.path.join(FRONTEND_DIR, "css", "style.css"),
        os.path.join(FRONTEND_DIR, "js", "api.js"),
        os.path.join(FRONTEND_DIR, "js", "app.js"),
        os.path.join(FRONTEND_DIR, "js", "dashboard.js"),
        os.path.join(FRONTEND_DIR, "js", "energy-data.js"),
        os.path.join(FRONTEND_DIR, "pages", "dashboard.html"),
        os.path.join(FRONTEND_DIR, "pages", "energy-data.html"),
        os.path.join(FRONTEND_DIR, "pages", "predictions.html"),
        os.path.join(FRONTEND_DIR, "pages", "reports.html"),
        os.path.join(FRONTEND_DIR, "pages", "login.html"),
    ]
    for path in expected_files:
        assert os.path.isfile(path), f"Required file missing: {path}"
        assert os.path.getsize(path) > 100, f"File appears too small or empty: {path}"


# =====================================================================
# 2. Semantic HTML & Accessibility Tests
# =====================================================================

def test_html_accessibility_and_semantics():
    """Verify semantic tags, headings hierarchy, and skip links across all HTML pages."""
    html_files = [
        os.path.join(FRONTEND_DIR, "index.html"),
        os.path.join(FRONTEND_DIR, "pages", "dashboard.html"),
        os.path.join(FRONTEND_DIR, "pages", "energy-data.html"),
        os.path.join(FRONTEND_DIR, "pages", "predictions.html"),
        os.path.join(FRONTEND_DIR, "pages", "reports.html"),
        os.path.join(FRONTEND_DIR, "pages", "login.html"),
    ]

    for file_path in html_files:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        # 1. Skip link for keyboard accessibility
        assert 'class="ev-skip-link"' in content, f"Missing accessible skip link in {os.path.basename(file_path)}"
        
        # 2. HTML5 doctype and lang attribute
        assert "<!DOCTYPE html>" in content or "<!doctype html>" in content.lower()
        assert '<html lang="en">' in content

        # 3. Viewport and meta description
        assert '<meta name="viewport"' in content
        assert '<meta name="description"' in content

        # 4. Heading structure (must have h1)
        assert "<h1" in content, f"Missing <h1> tag in {os.path.basename(file_path)}"

        # 5. Bootstrap 5 CSS link
        assert "bootstrap.min.css" in content


def test_navigation_and_layout_consistency():
    """Verify navigation links (Dashboard, Energy Data, Predictions, Reports, Settings, Logout)."""
    subpages = ["dashboard.html", "energy-data.html", "predictions.html", "reports.html"]
    
    for page in subpages:
        file_path = os.path.join(FRONTEND_DIR, "pages", page)
        with open(file_path, "r", encoding="utf-8") as f:
            html = f.read()

        # Layout containers
        assert "ev-app-shell" in html, f"Missing ev-app-shell in {page}"
        assert "ev-sidebar" in html, f"Missing ev-sidebar in {page}"
        assert "ev-top-navbar" in html, f"Missing ev-top-navbar in {page}"
        assert "ev-content-body" in html, f"Missing ev-content-body in {page}"
        assert "ev-app-footer" in html, f"Missing ev-app-footer in {page}"

        # Sidebar navigation items
        assert 'href="dashboard.html"' in html
        assert 'href="energy-data.html"' in html
        assert 'href="predictions.html"' in html
        assert 'href="reports.html"' in html
        assert 'data-bs-target="#settingsModal"' in html
        assert 'href="login.html"' in html

        # Active page indicator
        assert 'class="ev-nav-link active"' in html, f"Missing active nav link in {page}"

        # Settings modal present
        assert 'id="settingsModal"' in html, f"Missing settingsModal in {page}"
        assert 'id="settingEnergyUnit"' in html
        assert 'id="btnSaveSettings"' in html


# =====================================================================
# 3. CSS Component & Token Tests
# =====================================================================

def test_css_design_system():
    """Verify CSS tokens, colors, breakpoints, and reusable component classes in style.css."""
    css_path = os.path.join(FRONTEND_DIR, "css", "style.css")
    with open(css_path, "r", encoding="utf-8") as f:
        css = f.read()

    # Design tokens
    assert "--ev-primary:" in css
    assert "--ev-accent:" in css
    assert "--ev-dark:" in css
    assert "--ev-sidebar-width:" in css

    # Reusable components
    assert ".ev-card" in css
    assert ".ev-stat-card" in css
    assert ".ev-table" in css
    assert ".btn-ev-primary" in css
    assert ".btn-ev-outline" in css
    assert ".ev-badge" in css
    assert ".ev-state-box" in css
    assert ".ev-skeleton" in css
    assert ".ev-upcoming-card" in css

    # Responsive media query
    assert "@media (max-width: 991.98px)" in css
    assert ".ev-sidebar.show" in css
    assert ".ev-sidebar-backdrop.show" in css


# =====================================================================
# 4. JavaScript Client Library Tests
# =====================================================================

def test_javascript_api_client():
    """Verify ApiClient methods, base URL detection, and endpoints in api.js."""
    api_js_path = os.path.join(FRONTEND_DIR, "js", "api.js")
    with open(api_js_path, "r", encoding="utf-8") as f:
        code = f.read()

    assert "class ApiClient" in code
    assert "class ApiError" in code
    assert "_detectBaseUrl()" in code
    assert "async request(" in code
    assert "get(endpoint," in code
    assert "post(endpoint," in code
    assert "put(endpoint," in code
    assert "delete(endpoint," in code
    assert "const EnergyApi" in code
    assert "const UserApi" in code
    assert "const PredictionApi" in code


def test_dashboard_and_energy_data_scripts():
    """Verify DashboardController and EnergyDataController implementations."""
    dash_path = os.path.join(FRONTEND_DIR, "js", "dashboard.js")
    with open(dash_path, "r", encoding="utf-8") as f:
        dash_code = f.read()

    assert "DashboardController" in dash_code
    assert "EnergyApi.getSummary()" in dash_code
    assert "EnergyApi.getAll(" in dash_code
    assert "populateStatCards" in dash_code
    assert "populateHistoricalChart" in dash_code
    assert "populateRecentRecordsTable" in dash_code

    ed_path = os.path.join(FRONTEND_DIR, "js", "energy-data.js")
    with open(ed_path, "r", encoding="utf-8") as f:
        ed_code = f.read()

    assert "EnergyDataController" in ed_code
    assert "applyFilters" in ed_code
    assert "renderTable" in ed_code
    assert "renderPagination" in ed_code
    assert "openDetailModal" in ed_code


# =====================================================================
# 5. Live HTTP Server Asset & API Integration Tests
# =====================================================================

def test_http_frontend_assets_served():
    """Verify HTTP 200 for all frontend HTML, CSS, and JS assets."""
    endpoints = [
        "/frontend/index.html",
        "/frontend/pages/dashboard.html",
        "/frontend/pages/energy-data.html",
        "/frontend/pages/predictions.html",
        "/frontend/pages/reports.html",
        "/frontend/pages/login.html",
        "/frontend/css/style.css",
        "/frontend/js/api.js",
        "/frontend/js/app.js",
        "/frontend/js/dashboard.js",
        "/frontend/js/energy-data.js",
    ]

    for ep in endpoints:
        resp = requests.get(f"{BASE_URL}{ep}", timeout=5)
        assert resp.status_code == 200, f"Failed to fetch {ep}: HTTP {resp.status_code}"
        assert len(resp.content) > 100


def test_http_api_data_consumed_by_frontend():
    """Verify that backend API provides authentic data expected by the frontend."""
    # Summary endpoint
    resp = requests.get(f"{BASE_URL}/backend/api/energy/index.php?summary=1", timeout=5)
    assert resp.status_code == 200
    payload = resp.json()
    assert payload["success"] is True
    summary = payload["data"]
    assert summary["total_records"] == 24
    assert float(summary["total_consumption_kwh"]) == 11475365.26
    assert float(summary["avg_consumption_kwh"]) == 478140.22
    assert summary["building_id"] == "Hog_office_Betsy"

    # All records endpoint
    resp_records = requests.get(f"{BASE_URL}/backend/api/energy/index.php?sort=asc", timeout=5)
    assert resp_records.status_code == 200
    records_payload = resp_records.json()
    assert records_payload["success"] is True
    records = records_payload["data"]
    assert len(records) == 24
    assert records[0]["year"] == 2016
    assert records[0]["month"] == 1
    assert records[-1]["year"] == 2017
    assert records[-1]["month"] == 12
