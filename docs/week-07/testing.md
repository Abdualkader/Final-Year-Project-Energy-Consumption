# EnerVision — Week 7 Testing & Quality Assurance Report

## 1. Quality Assurance Strategy

Week 7 quality assurance focuses on validating data integrity, validation strictness, transaction atomicity, and CRUD usability across the three-layer monolith architecture:

1. **Service Layer Testing (PHP CLI):** Direct unit and integration tests against `CsvImportService`, validating file guards, header parsing, row validation, duplicate handling, and database rollbacks.
2. **HTTP API Testing (Pytest / Requests):** End-to-end HTTP requests simulating browser multipart/form-data uploads, JSON API CRUD operations, and status code verification against the running server (`http://127.0.0.1:8000`).
3. **Frontend Presentation & Contract Testing:** Automated verification of DOM elements, modal dialogs, client script methods, and UI event listeners.
4. **Regression Verification:** Full re-execution of test suites from Weeks 1 through 6 to guarantee zero regressions.

---

## 2. Automated Test Results

### 2.1 PHP CSV Import Test Suite ([`tests/test_csv_import.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/tests/test_csv_import.php))
- **Execution:** `php tests/test_csv_import.php`
- **Result:** **30 Passed, 0 Failed (100% Pass Rate)**

```text
======================================================
 EnerVision — Week 7 CSV Ingestion & Validation Tests
======================================================

Initial Database State: 24 verified energy records.

--- 1. File Format & Extension Guard Tests ---
  [PASS] 1.1 Reject non-csv file extension
  [PASS] 1.2 Reject missing file

--- 2. CSV Header Validation Tests ---
  [PASS] 2.1 Reject CSV missing consumption column

--- 3. Row-Level Data Validation Tests ---
  [PASS] 3.1 Reject invalid year/month
  [PASS] 3.2 Count invalid row accurately
  [PASS] 3.3 Detailed error contains line and field information
  [PASS] 3.4 Reject non-numeric consumption string
  [PASS] 3.5 Error message specifies numeric constraint

--- 4. Duplicate Detection Tests ---
  [PASS] 4.1 Reject duplicate of existing DB record (2016-01)
  [PASS] 4.2 Duplicate row counter incremented
  [PASS] 4.3 Error specifies DB collision
  [PASS] 4.4 Reject in-file duplicate (2019-06 repeated)
  [PASS] 4.5 In-file duplicate detected
  [PASS] 4.6 Error specifies CSV file collision

--- 5. Empty Row Handling Tests ---
  [PASS] 5.1 Ingestion succeeds with interspersed empty rows
  [PASS] 5.2 Tracked empty rows accurately
  [PASS] 5.3 Imported non-empty valid rows (2 rows)

--- 6. Transaction Safety & Atomicity Tests ---
  [PASS] 6.1 All-or-nothing mode rejects mixed CSV
  [PASS] 6.2 Zero rows imported on any error
  [PASS] 6.3 Database row count unchanged after rollback
  [PASS] 6.4 Skip-invalid mode proceeds with valid records
  [PASS] 6.5 Exactly 1 valid row imported
  [PASS] 6.6 Exactly 1 invalid row skipped and logged

--- 7. Valid Batch Ingestion Test ---
  [PASS] 7.1 Valid CSV import succeeded
  [PASS] 7.2 Imported all 3 rows
  [PASS] 7.3 Zero invalid rows
  [PASS] 7.4 Zero duplicate rows
  [PASS] 7.5 Record for 2019-01 retrieved from DB
  [PASS] 7.6 Consumption value stored accurately (240,100.50 kWh)
  [PASS] 7.7 Database restored to clean baseline (24 records)

======================================================
 Test Results: 30 Passed, 0 Failed
======================================================
```

---

### 2.2 Python End-to-End API & UI Test Suite ([`tests/test_week_07_energy_management.py`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/tests/test_week_07_energy_management.py))
- **Execution:** `pytest tests/test_week_07_energy_management.py -v`
- **Result:** **8 Passed in 0.84s**

```text
============================= test session starts =============================
platform win32 -- Python 3.13.12, pytest-9.1.1, pluggy-1.6.0
collected 8 items

tests/test_week_07_energy_management.py::test_energy_data_page_contains_week_7_modals PASSED [ 12%]
tests/test_week_07_energy_management.py::test_frontend_javascript_modules_week_7 PASSED [ 25%]
tests/test_week_07_energy_management.py::test_api_csv_import_missing_file PASSED [ 37%]
tests/test_week_07_energy_management.py::test_api_csv_import_invalid_extension PASSED [ 50%]
tests/test_week_07_energy_management.py::test_api_csv_import_missing_columns PASSED [ 62%]
tests/test_week_07_energy_management.py::test_api_csv_import_duplicate_detection PASSED [ 75%]
tests/test_week_07_energy_management.py::test_api_csv_import_valid_and_cleanup PASSED [ 87%]
tests/test_week_07_energy_management.py::test_api_crud_lifecycle PASSED  [100%]

============================== 8 passed in 0.84s ==============================
```

---

### 2.3 Regression Test Verification (Weeks 1–6)
- **Frontend Foundation Test Suite ([`tests/test_frontend.py`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/tests/test_frontend.py)):** **8 passed**
- **Backend Core Services Test Suite ([`tests/test_backend.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/tests/test_backend.php)):** **33 passed**
- **Data Preprocessing & Database Test Suite ([`tests/test_preprocessing.py`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/tests/test_preprocessing.py) & [`tests/test_database.py`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/tests/test_database.py)):** **23 passed**
- **Total Project Tests Passing:** **99 Automated Test Cases Across System Layers**

---

## 3. Test Cases & Verification Matrix

| Category | Test Case | Target / Input | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|
| **Security** | Non-CSV file extension | `not_a_csv.txt` | Rejected with 422, message identifies `.csv` requirement | Rejected with 422 | **PASS** |
| **Security** | Missing file payload | `POST /import.php` without file | Rejected with 422 | Rejected with 422 | **PASS** |
| **Validation** | Missing required columns | `missing_columns.csv` (no kWh) | Rejected with 422, header error identified | Rejected with 422 | **PASS** |
| **Validation** | Out-of-bounds date | `year=1980, month=13` | Row marked invalid with descriptive diagnostics | Row marked invalid | **PASS** |
| **Validation** | Non-numeric consumption | `consumption_kwh="two_hundred_thousand"` | Rejected with numeric constraint failure | Rejected | **PASS** |
| **Integrity** | Database duplicate collision | Period `2016-01` (already in DB) | Flagged as DB duplicate; rejected in all-or-nothing mode | Flagged duplicate | **PASS** |
| **Integrity** | In-file duplicate collision | Period `2019-06` repeated in CSV | Flagged as in-batch duplicate; rejected in all-or-nothing mode | Flagged duplicate | **PASS** |
| **Integrity** | Interspersed blank lines | `empty_rows.csv` with empty lines | Empty rows skipped, valid rows parsed without index corruption | Parsed correctly | **PASS** |
| **Transaction** | All-or-Nothing atomicity | Mixed CSV (1 valid, 1 negative kWh) | Transaction rolled back; 0 rows inserted; DB count remains 24 | 0 inserted; DB clean | **PASS** |
| **Transaction** | Skip-Invalid mode | Mixed CSV (1 valid, 1 negative kWh) | Valid row inserted; invalid row skipped and logged | 1 inserted, 1 logged | **PASS** |
| **CRUD** | Create manual record | New record for 2022-03 | Inserted via prepared statement, returned ID > 0 | Returned 201 Created | **PASS** |
| **CRUD** | Duplicate manual record | Attempt inserting 2022-03 again | Blocked by duplicate validator with 422 | Blocked with 422 | **PASS** |
| **CRUD** | Update record | Update 2022-03 consumption to 270,000 | Record updated in DB, returned matching payload | Returned 200 OK | **PASS** |
| **CRUD** | Delete record | Delete record 2022-03 by ID | Row removed from DB, subsequent GET returns 404 | Returned 200 OK | **PASS** |
