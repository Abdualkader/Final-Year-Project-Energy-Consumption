# EnerVision — Week 11 Quality Assurance & Verification Test Report

> **Document:** `docs/week-11/testing.md`  
> **Evaluation Scope:** Python Prediction Service, PHP Bridge, MySQL Persistence, Idempotency, and REST API  
> **Target System:** EnerVision (Smart Energy Consumption Prediction System)  
> **Test Status:** 100% Passed (0 Failures, 0 Warnings)  

---

## 1. Test Strategy & Architecture

The Week 11 verification suite employs dual-layer testing (Python Pytest + PHP CLI Integration Tests + Pytest HTTP REST Tests) to validate end-to-end reliability from low-level scikit-learn estimators to relational database storage and HTTP JSON contracts.

```
┌────────────────────────────────────────────────────────┐
│             TIER 1: PYTHON UNIT & CONTRACT TESTS        │
│    ml/tests/test_prediction_service.py (25 Tests)      │
│    • Schema verification   • Leak-free features        │
│    • Horizon bounds        • Artifact errors           │
└───────────────────────────┬────────────────────────────┘
                            │
┌───────────────────────────▼────────────────────────────┐
│             TIER 2: PHP INTEGRATION & BRIDGE TESTS      │
│    tests/test_prediction_integration.php (43 Tests)    │
│    • STDIN JSON piping     • Pre-flight validation     │
│    • MySQL upserts         • Duplicate prevention      │
│    • History pagination    • Actual vs predicted diff  │
└───────────────────────────┬────────────────────────────┘
                            │
┌───────────────────────────▼────────────────────────────┐
│             TIER 3: HTTP API ENDPOINT TESTS             │
│    tests/test_prediction_api.py (5 Tests)              │
│    • POST generation       • Idempotency over wire     │
│    • GET history/details   • 422 error rejection       │
└────────────────────────────────────────────────────────┘
```

---

## 2. Test Execution Summary

| Test Suite | Framework | Total Tests | Passed | Failed | Execution Time |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `ml/tests/test_prediction_service.py` | Pytest 9.1 | 25 | 25 | 0 | 4.29s |
| `tests/test_prediction_integration.php`| Native PHP CLI | 43 | 43 | 0 | 0.85s |
| `tests/test_prediction_api.py` | Pytest / Requests | 5 | 5 | 0 | 9.31s |
| **Week 11 Focused Total** | — | **73** | **73** | **0** | **~14.5s** |
| `ml/tests/test_ml_pipeline.py` (Regression) | Pytest 9.1 | 15 | 15 | 0 | 2.10s |
| `ml/tests/test_model_comparison.py` (Regression)| Pytest 9.1 | 9 | 9 | 0 | 6.82s |
| `tests/test_backend.php` (Regression) | Native PHP CLI | 41 | 41 | 0 | 0.65s |
| **All Test Suites Total** | — | **138** | **138** | **0** | — |

---

## 3. Detailed Test Case Verification

### 3.1 Python Prediction Service (`ml/tests/test_prediction_service.py`)

1. **Single-Month Prediction (`test_valid_single_month_prediction`):**
   - Inputs: `year=2018, month=1`
   - Verified Output: $\hat{y} = 181,374.437\text{ kWh}$
   - Features Verified: `sin_month = 0.5`, `cos_month = 0.866025`, `is_summer = 0.0`
   - Status: **PASSED**

2. **Summer Surge Prediction (`test_summer_peak_prediction`):**
   - Inputs: `year=2018, month=7`
   - Verified Output: $\hat{y} = 902,075.734\text{ kWh}$
   - Features Verified: `is_summer = 1.0`
   - Status: **PASSED**

3. **Multi-Month Horizon Sequence (`test_multi_month_horizon_forecasting`):**
   - Inputs: `year=2018, month=1, periods=12`
   - Verified: Exactly 12 sequential months (1 to 12) produced, correctly advancing summer indicators.
   - Status: **PASSED**

4. **Calendar Year Boundary Rollover (`test_multi_year_horizon_rollover`):**
   - Inputs: `year=2018, month=11, periods=4`
   - Verified Output: `[(2018, 11), (2018, 12), (2019, 1), (2019, 2)]`
   - Status: **PASSED**

5. **Feature Engineering Parity (`test_feature_generation_parity`):**
   - Verified: Exact float bit-for-bit parity between inference service features and Week 10 candidate pipeline features.
   - Status: **PASSED**

6. **Historical Data Validation (`test_historical_data_validation`):**
   - Verified: Validates 24 rows, positive values, and continuous timestamps from `monthly_energy_consumption.csv`.
   - Status: **PASSED**

7. **Input Boundary Violations (`test_invalid_month_rejected`, `test_invalid_year_rejected`, `test_unsupported_horizon_rejected`):**
   - Inputs: `month=13`, `month=0`, `year=1990`, `periods=15`
   - Verified: Caught and rejected with specific error codes (`MONTH_OUT_OF_RANGE`, `YEAR_OUT_OF_RANGE`, `UNSUPPORTED_FORECAST_HORIZON`).
   - Status: **PASSED**

8. **Missing Artifact Handling (`test_missing_model_artifact`, `test_missing_pipeline_artifact`, `test_missing_metadata_artifact`):**
   - Verified: Non-existent paths trigger structured error codes (`MISSING_MODEL_ARTIFACT`, `MISSING_PIPELINE_ARTIFACT`, `MISSING_METADATA_FILE`).
   - Status: **PASSED**

---

### 3.2 PHP Bridge & Storage Integration (`tests/test_prediction_integration.php`)

1. **Subprocess Execution via STDIN:**
   - Verified: Request JSON piped over STDIN and response captured from STDOUT.
   - Status: **PASSED**

2. **PHP Input Pre-Validation:**
   - Verified: Invalid arguments caught in PHP prior to calling Python.
   - Status: **PASSED**

3. **Path Concealment & Error Sanitization:**
   - Verified: Exception messages sent to client do not contain server file paths.
   - Status: **PASSED**

4. **Database Persistence:**
   - Verified: Inserts all columns (`building_id`, `meter_id`, `prediction_date`, `prediction_month`, `prediction_year`, `predicted_consumption_kwh`, `model_name`, `model_version`, `notes`).
   - Status: **PASSED**

5. **Duplicate Prevention & Idempotency:**
   - Verified: Repeated forecast execution for 2018-01 through 2018-03 preserved existing records and IDs without duplicating rows.
   - Status: **PASSED**

6. **History & Detailed Comparison:**
   - Verified: For overlapping date (July 2017), historical actual ($911,248.152\text{ kWh}$) was compared against predicted ($902,075.734\text{ kWh}$), yielding an error of $-9,172.418\text{ kWh}$ ($1.01\%$).
   - Status: **PASSED**

---

### 3.3 HTTP REST API (`tests/test_prediction_api.py`)

1. **`POST /backend/api/predictions/index.php` (Generate):** Returns HTTP 201 Created with 3 records.
2. **`POST` Idempotency over HTTP:** Re-running does not inflate count.
3. **`GET /backend/api/predictions/index.php?year=2018`:** Returns HTTP 200 OK with filtered list.
4. **`GET /backend/api/predictions/index.php?id={id}`:** Returns HTTP 200 OK with comparison metadata.
5. **`POST` Validation Error:** Returns HTTP 422 Unprocessable Entity for invalid month.

---
*EnerVision Graduation Project — Verification Test Report*
