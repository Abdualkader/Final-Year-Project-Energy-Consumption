# EnerVision — Master Quality Assurance & Test Plan (Week 13)

> **Document:** `docs/week-13/test_plan.md`  
> **System Name:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Target Building:** `Hog_office_Betsy` ($23,175\text{ m}^2$ Commercial Office Facility, BDG2)  
> **Primary Meter:** `electricity` ($\text{kWh}$)  
> **Milestone:** Release Candidate 1 (RC1) Quality Assurance  

---

## 1. Executive Summary & QA Objectives

Week 13 establishes the rigorous, multi-tier testing and verification framework for **EnerVision Release Candidate 1 (RC1)**. The objective is not to introduce experimental features, but to systematically test, stress, audit, and debug the complete three-layer monolithic application:

* **Presentation Layer:** HTML5, CSS3 (`app.css`, `style.css`), Bootstrap 5.3.3, Vanilla JavaScript (ES6+ modular controllers), Chart.js 4.4.
* **Application / API Layer:** Native PHP 8.2 MVC services (`EnergyDataService`, `PredictionService`, `UserService`, `CsvImportService`), REST controllers, authentication middleware (`AuthMiddleware`), and sandboxed execution bridge (`PythonPredictionBridge`).
* **Database Layer:** MySQL 8.0 InnoDB relational database with primary, unique, foreign key constraints, and performance indexes.
* **Machine Learning Pipeline:** Scikit-learn Ridge regression candidate model v2 (`candidate_model_v2.joblib`), pipeline transformers (`candidate_pipeline_v2.joblib`), metadata schema (`candidate_metadata_v2.json`), and standalone inference CLI (`predict.py`).

---

## 2. Testing Scope & Tier Architecture

The testing plan encompasses 10 distinct testing dimensions:

```
                            ┌───────────────────────────────────────────┐
                            │   1. End-to-End System Integration Tests  │
                            │      (Browser UI -> PHP -> ML -> MySQL)   │
                            ├───────────────────────────────────────────┤
                            │   2. Functional & Workflow Tests          │
                            │      (Navigation, Dashboard, Predictions) │
                            ├───────────────────────────────────────────┤
                            │   3. Security & Vulnerability Audits      │
                            │      (SQLi, Command Injection, Leakage)   │
                            ├───────────────────────────────────────────┤
                            │   4. REST API & HTTP Response Tests       │
                            │      (Status Codes, Envelopes, Methods)   │
                            ├───────────────────────────────────────────┤
                            │   5. Relational Database Integrity Tests  │
                            │      (Constraints, Foreign Keys, Upsert)  │
                            ├───────────────────────────────────────────┤
                            │   6. CSV Import & Transaction Atomicity   │
                            │      (Rollbacks, Deduplication, Malformed)│
                            ├───────────────────────────────────────────┤
                            │   7. ML Pipeline & Mathematical Parity    │
                            │      (Harmonics, Lags, Finite Predictions)│
                            ├───────────────────────────────────────────┤
                            │   8. Usability & Responsive Layout Tests  │
                            │      (Desktop, Tablet, Mobile Viewports)  │
                            ├───────────────────────────────────────────┤
                            │   9. Performance & Latency Benchmarks     │
                            │      (< 500ms API, < 3s Inference)        │
                            ├───────────────────────────────────────────┤
                            │  10. Full Monolith Regression Coverage    │
                            │      (276 Verified Automated Test Points) │
                            └───────────────────────────────────────────┘
```

---

## 3. Systematic Test Case Specifications

Each test case defines the Test ID, target feature, preconditions, execution steps, expected outcomes, and current status:

| Test ID | Target Feature | Preconditions | Execution Steps | Expected Outcome | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TC-NAV-01** | Page Delivery & Viewport | Web server active on port 8000 | Request GET for all 5 portal pages (`dashboard.html`, `energy-data.html`, `login.html`, `predictions.html`, `reports.html`). | Returns HTTP 200; contains HTML5 doctype, viewport meta tag, and Bootstrap 5 stylesheet. | **PASS** |
| **TC-NAV-02** | Session Identity DOM Elements | Active web server | Inspect DOM elements on authenticated pages for `sidebarUserName`, `sidebarUserEmail`, `sidebarUserAvatar`, `headerUserDropdown`, `menuLogoutBtn`. | All required DOM target IDs exist on all 4 portal pages for dynamic user state reflection. | **PASS** |
| **TC-NAV-03** | Sidebar Status Badges | Integrated predictions module | Inspect sidebar navigation link for Predictions on all portal pages. | Displays green `Integrated` badge, indicating active ML forecasting capability. | **PASS** |
| **TC-DASH-01** | Historical KPI Calculations | 24 months of BDG2 data in MySQL | Send GET to `/backend/api/dashboard/index.php`. Verify summary metrics. | `total_consumption_kwh` equals $11,475,365.26\text{ kWh}$; identifies July 2016 peak and Dec 2017 trough. | **PASS** |
| **TC-DASH-02** | Timeline Chronology & Filters | 24 months in database | Request dashboard with `year=2016` filter; check timeline ordering. | Returns exactly 12 records spanning Jan–Dec 2016 strictly in ascending chronological sequence. | **PASS** |
| **TC-DATA-01** | Energy Records Retrieval | Database seeded | Request GET `/backend/api/energy/index.php`. | Returns exactly 24 monthly records for building `Hog_office_Betsy` and meter `electricity`. | **PASS** |
| **TC-DATA-02** | Energy Data CRUD Workflow | Admin/Analyst access | Issue POST `/energy/create.php` for 2019-01; verify; update consumption; delete record. | Record created (201), duplicate blocked (422), record updated (200), record deleted (200). Baseline restored. | **PASS** |
| **TC-CSV-01** | CSV Format & Extension Guard | CSV import service active | Upload `.txt` file or empty payload to `/backend/api/energy/import.php`. | File rejected with HTTP 422; returns validation error: *"Only '.csv' files are accepted"*. | **PASS** |
| **TC-CSV-02** | CSV Transaction Rollback | Database contains 24 records | Upload mixed CSV containing valid rows interspersed with malformed row in `all_or_nothing` mode. | Entire batch aborted; transaction rolled back (`ROLLBACK`); zero rows inserted; DB remains 24 rows. | **PASS** |
| **TC-CSV-03** | CSV Duplicate Detection | Database seeded | Upload CSV containing record for 2016-01 (existing in DB). | Duplicate detected; logged in collision report; no duplicate row created. | **PASS** |
| **TC-PRED-01** | ML Single-Month Inference | Candidate Model v2 loaded | Send POST to `/predictions/index.php` with `year=2018`, `month=1`, `periods=1`. | Invokes `predict.py`; returns January 2018 forecast of $\approx 181,374.44\text{ kWh}$; persists to MySQL. | **PASS** |
| **TC-PRED-02** | ML Multi-Month Projection | Model pipeline active | Send POST with `year=2018`, `month=1`, `periods=12`. | Generates 12 sequential monthly forecasts; values are finite, positive, and show summer cooling surge. | **PASS** |
| **TC-PRED-03** | Prediction Idempotency | Forecast already generated | Re-run identical POST generation request for 2018 periods 1–6. | Updates records in place via `ON DUPLICATE KEY UPDATE`; database row count unchanged; IDs preserved. | **PASS** |
| **TC-PRED-04** | Historical Baseline Variance | July 2017 record in DB | Generate prediction for July 2017 (`periods=1`); query `/predictions/index.php?id={id}`. | `has_actual` is true; `actual_consumption_kwh` = 911,248.152; percentage error is $\approx 1.01\%$. | **PASS** |
| **TC-PRED-05** | Horizon Boundary Enforcement | Max horizon set to 12 | Submit POST with `periods=15` or `periods=0`. | Request rejected with HTTP 422; validation message specifies horizon between 1 and 12 months. | **PASS** |
| **TC-AUTH-01** | Credential Verification | Seeded users in DB | Attempt login with invalid password; then with valid password. | Invalid returns HTTP 401; valid returns HTTP 200 with user profile; sets HttpOnly session cookie. | **PASS** |
| **TC-AUTH-02** | Session State & Termination | Authenticated session | Query `auth/me.php` -> authenticated; call `auth/logout.php` -> unauthenticated. | Session active before logout; cookie cleared and session destroyed post-logout. | **PASS** |
| **TC-SEC-01** | SQL Injection Defense | Database layer | Supply SQL injection string (`' OR 1=1 --`) in query parameter `building_id`. | Safely bound via PDO prepared statement; returns empty list (0 records); no SQL syntax error. | **PASS** |
| **TC-SEC-02** | Command Injection Defense | Subprocess bridge | Supply shell injection string (`2018; cat /etc/passwd`) in `year` parameter. | Rejected by strict server-side `Validation::year()` with HTTP 422; process bridge never executed. | **PASS** |
| **TC-SEC-03** | Information Disclosure Prevention | Public API endpoints | Trigger 500 error or pass non-numeric ID to API. | Returns sanitized JSON error; raw PHP exception, stack trace, and database paths are omitted. | **PASS** |
| **TC-SEC-04** | HTTP Method Restrictions | REST endpoints | Send PUT to `auth/login.php` or GET to `energy/import.php`. | Returns HTTP 405 Method Not Allowed with standardized error envelope. | **PASS** |
| **TC-DB-01** | Relational Baseline Parity | Database connected | Execute direct SQL aggregate query on `energy_data`. | Exactly 24 records; sum = $11,475,365.26\text{ kWh}$; earliest = 2016-01-01; latest = 2017-12-01. | **PASS** |
| **TC-DB-02** | Relational Constraint Integrity | InnoDB schema active | Attempt direct insert of duplicate `(building_id, meter_id, year, month)` into `energy_data`. | MySQL raises `IntegrityError (1062)` unique constraint violation; transaction rolled back. | **PASS** |
| **TC-ML-01** | Model Artifact & Metadata | Filesystem check | Verify `candidate_model_v2.joblib`, `candidate_pipeline_v2.joblib`, `candidate_metadata_v2.json`. | Artifacts exist, load cleanly; metadata schema defines $R^2 = 0.8807$, $\text{MAE} = 81,003\text{ kWh}$. | **PASS** |
| **TC-PERF-01** | API Response Latency | Web server running | Measure latency for `/energy/index.php`, `/dashboard/index.php`, and `/predictions/index.php?history=1`. | All endpoints respond in $< 200\text{ ms}$, well within the 500ms interactive user experience budget. | **PASS** |

