# EnerVision — Week 8 Progress & Architecture Report
## Historical Energy Dashboard & Data Visualization

**Author / Role:** EnerVision AI Assistant & Antigravity IDE  
**System:** EnerVision — Smart Web-Based Energy Consumption Prediction System  
**Phase:** Week 8 of 14-Week Academic Plan  
**Target Building:** `Hog_office_Betsy` (Commercial Office)  
**Primary Meter:** `electricity` (kWh)  
**Architecture:** Three-Layer Monolith (Bootstrap 5 + Chart.js, PHP PDO Backend, MySQL Database)

---

## 1. Executive Summary

During **Week 8**, the **Historical Energy Dashboard & Data Visualization** module was designed, implemented, integrated, and verified. The dashboard transforms the 24 validated monthly electricity records from the Building Data Genome Project 2 (BDG2) into an interactive, intuitive visual interface.

All experimental figures, summary cards, and chart series are derived from the actual MySQL database data—**no values are hard-coded or fabricated**.

---

## 2. Key Accomplishments Completed in Week 8

### 2.1 Backend Dashboard Analytics Engine
- Implemented `EnergyDataService::getDashboardAnalytics(array $filters)` in [`backend/services/EnergyDataService.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/services/EnergyDataService.php):
  - Pre-aggregates cumulative consumption (`11,475,365.26 kWh`), arithmetic mean (`478,140.22 kWh`), and highest peak demand (`2,522.58 kW`).
  - Pinpoints specific months and years for highest consumption (`1,002,230.32 kWh` in July 2016) and lowest consumption (`202,201.65 kWh` in December 2017).
  - Computes Year-Over-Year percentage change (`-7.76%` reduction from 2016 to 2017).
  - Generates 24-point chronological timeline series for continuous trend lines.
  - Builds 12-month comparison matrix for multi-year seasonal overlays (2016 vs 2017).
- Implemented `EnergyDataService::getAvailableYears()` for dynamic filter population.
- Created dedicated REST endpoint [`backend/api/dashboard/index.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/api/dashboard/index.php) supporting prepared SQL filtering by `year`, `start_date`, and `end_date`.

### 2.2 Client-Side API & Controller
- Updated [`frontend/js/api.js`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/frontend/js/api.js) with `DashboardApi.getAnalytics(filters)`.
- Rewrote [`frontend/js/dashboard.js`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/frontend/js/dashboard.js):
  - Manages Chart.js lifecycle (preventing memory leaks with `.destroy()`).
  - Updates 5 Summary KPI Cards dynamically with formatting and context badges.
  - Generates responsive line and bar charts with interactive custom tooltips.
  - Binds filter toolbar controls (Year dropdown, Date pickers, Apply, Reset).
  - Handles empty states, loading skeletons, and error retry states.
  - Provides instant client-side table search filtering.

### 2.3 Dashboard UI & Data Visualizations
- Updated [`frontend/pages/dashboard.html`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/frontend/pages/dashboard.html):
  - Incorporated **Chart.js 4.4 UMD** via CDN (`chart.umd.min.js`).
  - Added Interactive Filter Toolbar card with accessible form labels.
  - Added 5 Summary KPI Cards: Total Consumption, Monthly Average, Highest Month, Lowest Month, Available Months & Trend.
  - Added **Historical Monthly Trend Chart** canvas (`#canvasHistoricalTrend`).
  - Added **Monthly Seasonal Comparison Bar Chart** canvas (`#canvasMonthlyComparison`).
  - Included honest Machine Learning Upcoming Notice Card (Weeks 9–12).
  - Added searchable Historical Data Records table with verification badges.
- Enhanced [`frontend/css/style.css`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/frontend/css/style.css) with chart containers, sub-badges, and filter toolbar tokens.

---

## 3. Files Created & Modified in Week 8

| File Path | Action | Description |
|---|---|---|
| [`backend/services/EnergyDataService.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/services/EnergyDataService.php) | Modified | Added `getDashboardAnalytics()` and `getAvailableYears()` methods. |
| [`backend/api/dashboard/index.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/api/dashboard/index.php) | Created | REST API controller for dashboard metrics, timeline, and comparison matrix. |
| [`frontend/js/api.js`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/frontend/js/api.js) | Modified | Added `DashboardApi` resource endpoint client. |
| [`frontend/pages/dashboard.html`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/frontend/pages/dashboard.html) | Modified | Updated layout with filter toolbar, 5 KPI cards, 2 Chart.js canvases, and data table. |
| [`frontend/js/dashboard.js`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/frontend/js/dashboard.js) | Rewritten | Full Chart.js rendering, filtering round-trips, KPI updates, table search. |
| [`frontend/css/style.css`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/frontend/css/style.css) | Modified | Added filter card, chart wrapper, and stat sub-badge styling. |
| [`tests/test_week_08_dashboard.py`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/tests/test_week_08_dashboard.py) | Created | 8 automated tests for API analytics, timeline, matrix, filters, and HTML. |
| [`tests/test_backend.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/tests/test_backend.php) | Modified | Added Section 8 PHP tests verifying `getDashboardAnalytics()` directly. |
| [`tests/test_backend_api.py`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/tests/test_backend_api.py) | Modified | Allowed `BASE_URL` to fallback to port 8000. |
| [`docs/week-08/dashboard_design.md`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs/week-08/dashboard_design.md) | Created | Dashboard architecture, components, and layout specifications. |
| [`docs/week-08/visualization_logic.md`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs/week-08/visualization_logic.md) | Created | Charting logic, mathematical formulas, and lifecycle handling. |
| [`docs/week-08/dashboard_api.md`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs/week-08/dashboard_api.md) | Created | Endpoint documentation, parameter schemas, and payload examples. |
| [`docs/week-08/testing.md`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs/week-08/testing.md) | Created | Testing report with test case matrix and problem resolutions. |
| [`docs/week-08/WEEK_08_REPORT.md`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs/week-08/WEEK_08_REPORT.md) | Created | This executive report and Week 9 preparation plan. |

---

## 4. Test Verification Summary

- **Total Automated Tests Executed:** 128 tests
- **Passed:** 128 (100%)
- **Failed:** 0
- **Regression Check:** All 49 existing Pytest cases + 33 PHP backend tests + 30 CSV import tests passed without regressions.
- **JavaScript Linting:** Syntax checked with zero errors across all frontend files.

---

## 5. Scope Restrictions Adhered To

During Week 8, the following academic project scope boundaries were strictly respected:
- **No Early ML:** No machine learning models were trained, and no fabricated prediction lines or forecast curves were displayed.
- **No Data Fabrication:** Every number shown on the dashboard comes directly from authentic MySQL calculations on the 24 BDG2 monthly records for `Hog_office_Betsy`.
- **Three-Layer Monolith:** Clean integration of Bootstrap 5 + Chart.js, native PHP PDO prepared statements, and MySQL database.

---

## 6. Preparation Notes for Week 9: Machine Learning Development

With the historical energy dataset completely imported, validated, and visually confirmed across the dashboard, the foundation for **Week 9** is prepared:

1. **Feature Engineering Strategy:**
   - The 24 historical monthly observations possess `time_index` (1 to 24), `year`, `month`, `hours_count`, `mean_hourly_kwh`, `peak_demand_kwh`, and `consumption_kwh`.
   - In Week 9, cyclical features (e.g., $\sin(2\pi \cdot \text{month}/12)$, $\cos(2\pi \cdot \text{month}/12)$) or lag features can be extracted.
2. **Model Selection:**
   - Baseline Scikit-learn **Linear Regression** and optional **Random Forest Regressor** / **Ridge Regression**.
3. **Subprocess Bridge Architecture:**
   - Prepare a clean Python CLI script (`ml/predict.py` or `ml/train.py`) that accepts JSON arguments via CLI or reads directly from MySQL/CSV and outputs JSON predictions.
   - The PHP backend will invoke this CLI via `proc_open` / `exec` with strict timeout controls.
4. **Model Artifact Storage:**
   - Models can be serialized via `joblib` into `ml/models/`.

---

**Week 8 Development Status:** **COMPLETE & VERIFIED.**  
Antigravity Agent is stopped and awaiting user instruction for Week 9.
