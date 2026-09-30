# EnerVision — Backend Verification & Testing Documentation

> **System Name:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Milestone:** Week 5 of 14  
> **Testing Strategy:** Dual-Tier Verification (Native PHP Services Harness + Python Pytest HTTP Integration)  
> **Total Test Assertions:** 43 (33 PHP Service Assertions + 10 Pytest HTTP Tests)  
> **Pass Rate:** 100% (43 / 43 Passed)  

---

## 1. Testing Philosophy & Scope

In accordance with academic engineering standards, testing in Week 5 verifies:
1. **Database Communication:** PDO connectivity, UTF-8 MB4 character set, and native prepared statement emulation disabling.
2. **Domain Service Operations:** Accurate record retrieval, multi-parameter filtering, and authentic BDG2 statistical aggregation.
3. **Data Integrity & CRUD Operations:** Insertions, updates, deletions, and strict duplicate rejection on `(building_id, meter_id, year, month)`.
4. **Input Validation:** Boundary checking on years ($2000–2100$), months ($1–12$), non-negative energy consumption, email syntax, and string lengths.
5. **Security & Authentication:** BCrypt password hashing, timing-safe credential verification, password masking, and session lifecycle control.
6. **HTTP API Over-the-Wire:** Real HTTP requests sent to the local Apache web server testing JSON serialization, query parameter handling, and HTTP status codes (200, 201, 404, 422).

---

## 2. Test Suite 1: PHP Backend Services Test (`tests/test_backend.php`)

* **Execution Command:**
  ```powershell
  & "C:\xampp\php\php.exe" tests/test_backend.php
  ```
* **Status:** **33 Passed, 0 Failed (100%)**

### Detailed Assertion Breakdown:

#### 1. Database Connection & PDO Lifecycle (4 tests)
* `1.1` Database connection is alive (`Database::isConnected() == true`).
* `1.2` `Database::getConnection()` returns valid `PDO` instance.
* `1.3` PDO error mode is strictly `PDO::ERRMODE_EXCEPTION`.
* `1.4` Prepared statement emulation is disabled (`PDO::ATTR_EMULATE_PREPARES == false`), ensuring server-side native SQL preparation.

#### 2. EnergyDataService Query & Aggregation Tests (8 tests)
* `2.1` `getAll()` returns all 24 authentic monthly records.
* `2.2` `getByYear(2016)` returns exactly 12 calendar records.
* `2.3` `getByYear(2017)` returns exactly 12 calendar records.
* `2.4` `getByMonth(7)` returns 2 observations corresponding to July 2016 and July 2017.
* `2.5` `getByDateRange('2016-01-01', '2016-06-01')` returns 6 records for H1 2016.
* `2.6` `getByYearRange(2016, 2017)` returns all 24 records.
* `2.7` `getSummaryMetrics()` matches exact authentic BDG2 figures:
  * Total Consumption: $11,475,365.26\text{ kWh}$
  * Minimum Month: $202,201.65\text{ kWh}$ (Nov 2017)
  * Maximum Month: $1,002,230.32\text{ kWh}$ (Aug 2016)
* `2.8` `getById(1)` returns hydrated `EnergyData` domain model object with typed attributes.

#### 3. EnergyDataService CRUD Operations (5 tests)
* `3.1` `create()` inserts new valid energy record with generated ID.
* `3.2` `create()` enforces uniqueness and rejects duplicate `(building_id, meter_id, year, month)`.
* `3.3` `update()` updates energy consumption and peak load metrics accurately.
* `3.4` `delete()` removes the test record, and subsequent `getById()` returns `null`.
* `3.5` `delete()` rejects non-existent IDs with an `InvalidArgumentException`.

#### 4. Validation Engine Boundary Tests (2 tests)
* `4.1` Validation engine rejects required empty strings, out-of-range years (`1980`), invalid months (`13`), negative consumption (`-50.0`), and invalid emails (`not-an-email`).
* `4.2` Validation engine approves compliant inputs.

#### 5. UserService & Authentication Tests (6 tests)
* `5.1` `findByEmail('admin@enervision.local')` retrieves seeded admin account.
* `5.2` `verifyCredentials()` succeeds with valid BCrypt password (`AdminPassword123!`).
* `5.3` `verifyCredentials()` rejects invalid password attempt (`WrongPassword123!`).
* `5.4` `emailExists()` confirms existing email.
* `5.5` `emailExists()` returns `false` for unregistered email.
* `5.6` `create()` creates a new user with secure BCrypt hash (`cost: 10`).

#### 6. PredictionService Preparedness Tests (3 tests)
* `6.1` `savePrediction()` stores prediction record with target building and algorithm metadata.
* `6.2` `getById()` retrieves saved prediction record.
* `6.3` `delete()` safely removes test prediction record.

#### 7. AuthMiddleware Session Tests (5 tests)
* `7.1` `AuthMiddleware::startSession()` activates secure PHP session.
* `7.2` `AuthMiddleware::check()` returns `false` prior to login.
* `7.3` `AuthMiddleware::login()` sets active session user payload.
* `7.4` `AuthMiddleware::user()` returns authenticated user array.
* `7.5` `AuthMiddleware::logout()` clears session state and expires cookie.

---

## 3. Test Suite 2: Python HTTP API End-to-End Test (`tests/test_backend_api.py`)

* **Execution Command:**
  ```powershell
  python -m pytest tests/test_backend_api.py -v
  ```
* **Status:** **10 Passed in 0.47s (100%)**

### Endpoint Test Summary:
| Test Function | Target Endpoint | HTTP Method | Expected Status | Verified Behavior |
| :--- | :--- | :---: | :---: | :--- |
| `test_api_energy_index_all` | `/energy/index.php` | GET | `200 OK` | Retrieves all 24 monthly records in JSON format |
| `test_api_energy_summary_metrics` | `/energy/index.php?summary=1` | GET | `200 OK` | Validates cumulative $11.48\text{ GWh}$ total and extremes |
| `test_api_energy_filtering_by_year_and_month` | `/energy/index.php?year=2016` | GET | `200 OK` | Validates 12 records filtered by year |
| `test_api_energy_date_range_filter` | `/energy/index.php?start_date=...` | GET | `200 OK` | Validates 6 records for H1 2016 |
| `test_api_energy_get_single` | `/energy/get.php?id=1` | GET | `200 OK` | Returns single hydrated JSON object |
| `test_api_energy_get_non_existent` | `/energy/get.php?id=999999` | GET | `404 Not Found` | Returns structured error envelope |
| `test_api_energy_crud_workflow` | `/energy/create.php`, `update.php`, `delete.php` | POST | `201`, `422`, `200` | Full CRUD lifecycle: insert, duplicate block, edit, delete |
| `test_api_users_get_and_masking` | `/users/get.php` | GET | `200 OK` | Returns users and ensures `password` key is omitted |
| `test_api_users_validation_rejection` | `/users/create.php` | POST | `422 Unprocessable` | Rejects malformed email and short password |
| `test_api_predictions_index` | `/predictions/index.php` | GET | `200 OK` | Verifies predictions endpoint responsiveness |

---

## 4. Overall Project Regression Status

Running the complete Pytest suite validates all previous project milestones without regression:
```powershell
python -m pytest tests/ -v
```
* **Result:** **33 Passed in 3.54s**
  * 10 API Integration Tests (`tests/test_backend_api.py`)
  * 8 MySQL Schema & Database Tests (`tests/test_database.py`)
  * 7 Monthly Aggregation & Feature Tests (`tests/test_monthly_aggregation.py`)
  * 8 Preprocessing & Cleaning Tests (`tests/test_preprocessing.py`)
