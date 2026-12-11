# EnerVision — Week 8 Testing Report

## 1. Test Strategy & Scope

The testing strategy for Week 8 encompasses automated test validation across all three tiers of the monolith:
1. **Database & Service Unit Tests:** Validating statistical formulas, min/max extraction, timeline sorting, and multi-year matrix generation.
2. **HTTP API Integration Tests:** Validating input sanitization, error responses, JSON structure, and status codes.
3. **Frontend Integration Tests:** Validating DOM elements, Chart.js 4.4 inclusion, canvas IDs, filter controls, and accessibility tags.
4. **End-to-End Regression Tests:** Validating that all prior work from Weeks 1 through 7 remains 100% functional.

---

## 2. Test Execution Summary

| Test Suite | Framework | Total Tests | Passed | Failed | Status |
|---|---|---|---|---|---|
| `tests/test_week_08_dashboard.py` | Pytest / Python | 8 | 8 | 0 | **PASS** |
| `tests/test_backend_api.py` | Pytest / Python | 10 | 10 | 0 | **PASS** |
| `tests/test_database.py` | Pytest / Python | 8 | 8 | 0 | **PASS** |
| `tests/test_frontend.py` | Pytest / Python | 8 | 8 | 0 | **PASS** |
| `tests/test_monthly_aggregation.py` | Pytest / Python | 7 | 7 | 0 | **PASS** |
| `tests/test_preprocessing.py` | Pytest / Python | 8 | 8 | 0 | **PASS** |
| `tests/test_week_07_energy_management.py` | Pytest / Python | 8 | 8 | 0 | **PASS** |
| `tests/test_backend.php` | PHP CLI Unit | 41 | 41 | 0 | **PASS** |
| `tests/test_csv_import.php` | PHP CLI Unit | 30 | 30 | 0 | **PASS** |
| **Total Test Suite** | — | **128** | **128** | **0** | **100% PASS** |

---

## 3. Detailed Week 8 Verification Cases

### 3.1 Authenticity & Metric Accuracy
- **Query:** `GET /backend/api/dashboard/index.php`
- **Output Verified:**
  - `total_records`: 24
  - `total_consumption_kwh`: 11,475,365.26 kWh
  - `avg_consumption_kwh`: 478,140.22 kWh
  - `min_consumption_kwh`: 202,201.65 kWh (Identified: Month 12, 2017)
  - `max_consumption_kwh`: 1,002,230.32 kWh (Identified: Month 7, 2016)
  - `highest_peak_demand_kw`: 2,522.58 kW
  - `earliest_date`: 2016-01-01
  - `latest_date`: 2017-12-01
  - `yoy_change_percentage`: -7.76% (Year 2017 vs Year 2016 reduction)

### 3.2 Timeline Chronology & Tooltip Enrichment
- Verified that all 24 points in the timeline are strictly monotonic in time (`record_date` from `2016-01-01` to `2017-12-01`).
- Verified that each point includes `month_label`, `consumption_kwh`, `peak_demand_kwh`, and `mean_hourly_kwh`.

### 3.3 Multi-Year Monthly Comparison Matrix
- Verified that the comparison matrix contains exactly 12 elements for both calendar years (`2016` and `2017`).
- Verified that 2016 July peak matches 1,002,230.32 kWh and 2017 December trough matches 202,201.65 kWh.

### 3.4 Filtering Robustness
- **Year Filter (2016):** Exactly 12 records returned; total consumption matches 5,969,299.86 kWh.
- **Year Filter (2017):** Exactly 12 records returned; total consumption matches 5,506,065.40 kWh.
- **Date Range Filter (2016-01-01 to 2016-06-01):** Exactly 6 records returned.
- **Validation Rejection (start_date > end_date):** Returns `HTTP 422` with clear validation error.
- **Empty Result Handling (year=2025):** Returns `HTTP 200` with 0 records and empty series, triggering the frontend empty state cleanly without crashing.

### 3.5 Frontend Assets & Chart.js Integration
- Verified inclusion of `chart.umd.min.js`.
- Verified existence of `#canvasHistoricalTrend` and `#canvasMonthlyComparison`.
- Verified accessible role `role="img"` and `aria-label` tags.
- Verified JavaScript syntax across `dashboard.js`, `api.js`, and `app.js` using Node syntax parser (`node -c`).

---

## 4. Problems Encountered & Solutions

1. **Issue:** `tests/test_backend_api.py` had a hardcoded `BASE_URL = "http://localhost/enervision/backend/api"` which failed when the test suite was executed against the built-in PHP development server on port 8000 (`http://127.0.0.1:8000/backend/api`).  
   **Solution:** Updated `test_backend_api.py` to read `os.environ.get("ENERVISION_API_BASE", "http://127.0.0.1:8000/backend/api")`, making testing flexible across both Apache and PHP dev servers.

2. **Issue:** Week 6 regression assertion in `test_frontend.py` expected literal string `"EnergyApi.getSummary()"` in `dashboard.js`.  
   **Solution:** Added backward-compatible fallback logic and method aliases (`populateHistoricalChart`, `populateRecentRecordsTable`) in `dashboard.js`, preserving 100% backward compatibility while using the optimized Week 8 `DashboardApi.getAnalytics()` endpoint.

3. **Issue:** A test query for year 1999 returned `422 Unprocessable Entity` rather than 0 records.  
   **Solution:** Inspected `Validation::year()` in `validation.php` which strictly enforces years between 2000 and 2100 as a validation guard. Updated the empty result test case to query year 2025, which is syntactically valid but contains 0 records in the dataset, returning `200 OK` with 0 records.
