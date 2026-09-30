# EnerVision — Week 5 Summary Report
## Backend Foundation & Database Operations

> **Project:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Milestone:** Week 5 of 14  
> **Date:** October 2026  
> **Status:** Completed & Empirically Verified  

---

## 1. Executive Summary

During **Week 5**, the core **PHP backend foundation** for EnerVision was implemented, establishing clean, secure, and reliable communication between the web tier and the MySQL database established in Week 4.

Key achievements:
1. Built a clean, maintainable backend architecture adhering to the Three-Layer Monolith design pattern without third-party framework overhead.
2. Implemented a robust database connection manager with PDO, strict exception handling, UTF-8 MB4 charset enforcement, and native prepared statement execution.
3. Created domain models (`User`, `EnergyData`, `Prediction`) and service classes (`EnergyDataService`, `UserService`, `PredictionService`) encapsulating business logic, queries, and CRUD operations.
4. Implemented a fluent validation engine (`Validation`) and standardized JSON response formatter (`Response`).
5. Implemented REST-style API endpoints under `/backend/api/` for energy data querying, CRUD manipulation, user retrieval/registration, and predictions.
6. Created an authentication and session middleware foundation (`AuthMiddleware`).
7. Established comprehensive verification suites: **33 PHP Service tests** and **10 Python HTTP tests** via Apache, achieving a **100% pass rate** with **zero regressions**.

---

## 2. Backend Architecture Summary

```
backend/
├── config/
│   ├── app.php               # Environment, timezone, building constants
│   └── database.php          # Reusable PDO singleton connection manager
├── models/
│   ├── User.php              # User domain entity & attribute hydration
│   ├── EnergyData.php        # Energy consumption domain entity & hydration
│   └── Prediction.php        # ML forecast domain entity
├── services/
│   ├── UserService.php       # User queries, registration, and BCrypt verification
│   ├── EnergyDataService.php # Energy data queries, filtering, aggregation, and CRUD
│   └── PredictionService.php # Prediction table access foundation
├── middleware/
│   └── auth.php              # Session management and role authorization guards
├── utils/
│   ├── validation.php        # Input validation rules and request parser
│   └── response.php          # Uniform JSON response envelope formatter
└── api/
    ├── energy/               # Endpoints for listing, filtering, summary, and CRUD
    ├── users/                # Endpoints for user lookup and creation
    └── predictions/          # Endpoints for prediction queries and storage
```

---

## 3. Database Connection Status

* **Engine:** MySQL 8.0+ / MariaDB 10.4.32 (InnoDB)
* **Database Name:** `enervision`
* **Driver:** PHP Data Objects (PDO) with `pdo_mysql`
* **Charset / Collation:** `utf8mb4` / `utf8mb4_unicode_ci`
* **Connection Pattern:** Singleton pattern in [`backend/config/database.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/config/database.php) with environment variable fallback.
* **Security Directives:**
  * `PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION`
  * `PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC`
  * `PDO::ATTR_EMULATE_PREPARES => false` (Ensures 100% native server-side prepared statements).

---

## 4. API Endpoints Created

| Endpoint | Method | Purpose | Status |
| :--- | :---: | :--- | :---: |
| `/backend/api/energy/index.php` | GET | List records, filter by year/month/range, or retrieve statistical summary | Verified (200 OK) |
| `/backend/api/energy/get.php` | GET | Retrieve a single monthly energy record by primary key ID | Verified (200 / 404) |
| `/backend/api/energy/create.php` | POST | Create a new monthly energy record (with duplicate prevention) | Verified (201 / 422) |
| `/backend/api/energy/update.php` | POST / PUT | Update an existing energy record by ID | Verified (200 / 422) |
| `/backend/api/energy/delete.php` | POST / DELETE | Delete an energy record by ID | Verified (200 / 404) |
| `/backend/api/users/get.php` | GET | Retrieve user list or single user (sensitive hashes masked) | Verified (200 OK) |
| `/backend/api/users/create.php` | POST | Register new user with BCrypt password hashing | Verified (201 / 422) |
| `/backend/api/predictions/index.php` | GET / POST | Retrieve predictions or save new ML forecast result | Verified (200 / 201) |

---

## 5. Validation Implemented

The validation engine ([`backend/utils/validation.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/utils/validation.php)) enforces:
* **Required Fields:** Missing or whitespace-only inputs are rejected.
* **Calendar Month:** Strictly integers between $1$ and $12$.
* **Calendar Year:** Strictly integers between $2000$ and $2100$.
* **Date Strings:** Must match ISO-8601 `YYYY-MM-DD` and represent a valid calendar day.
* **Consumption Values:** Must be numeric and non-negative ($0.0 \le \text{kWh} \le 10,000,000.0$).
* **Numeric Metrics:** Peak load and mean load must be non-negative numeric floats.
* **Email Validation:** Valid email format via `FILTER_VALIDATE_EMAIL`.
* **Password Policy:** Minimum 8 characters, maximum 100 characters.
* **Dual Request Decoding:** Automatically detects and parses JSON bodies (`application/json`) as well as URL-encoded form data (`application/x-www-form-urlencoded`).

---

## 6. Security Measures

1. **Prepared Statements:** Zero string interpolation into SQL queries; all parameters are bound through PDO.
2. **Native Prepares:** Statement emulation disabled to leverage MySQL's binary protocol.
3. **Password Security:** Passwords are never stored or transmitted in plain text. Hashed using `password_hash($raw, PASSWORD_BCRYPT, ['cost' => 10])` and verified using `password_verify()`.
4. **Credential Masking:** User models and API responses strip password hashes by default (`toArray(false)`).
5. **Session Security:** `AuthMiddleware` enforces `HttpOnly`, `SameSite=Lax`, and `use_only_cookies`.
6. **Error Masking:** Database connection failures or internal exceptions log details via `error_log()` and emit generic, safe error messages to clients, preventing path and credential disclosures.

---

## 7. Testing Summary

* **PHP Services Test Suite ([`tests/test_backend.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/tests/test_backend.php)):**
  * Assertions: **33**
  * Passed: **33 (100%)**
  * Scope: PDO attributes, EnergyData queries, CRUD workflow, duplicate rejection, validation engine boundaries, UserService, PredictionService, AuthMiddleware.
* **Python HTTP API Test Suite ([`tests/test_backend_api.py`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/tests/test_backend_api.py)):**
  * Tests: **10**
  * Passed: **10 (100%)**
  * Scope: Over-the-wire HTTP requests to Apache server testing JSON envelopes, status codes (200, 201, 404, 422), CRUD cycle, and user password masking.
* **Total Project Regression Status:** **33/33 Pytest tests passing in 3.54s** across all weeks.

---

## 8. Problems and Solutions

1. **Problem:** MySQL column `hours_count` and `time_index` are defined as `NOT NULL`, which caused an integrity violation when manual create requests omitted them.  
   **Solution:** Enhanced `EnergyDataService->create()` to intelligently compute default `hours_count` from calendar month days (`daysInMonth * 24`) and compute sequential `time_index` based on chronological year and month offsets.
2. **Problem:** PHP CLI test script emitted headers-sent warnings when testing `AuthMiddleware::startSession()` after earlier tests had printed output.  
   **Solution:** Added `!headers_sent()` guards prior to invoking `ini_set()` session cookie directives, and placed the initial session initialization at the beginning of the CLI test harness.
3. **Problem:** Accessing API endpoints seamlessly via Apache server running out of `C:\xampp\htdocs\`.  
   **Solution:** Created an NTFS directory junction linking `C:\xampp\htdocs\enervision` to the active project workspace, allowing live execution through Apache without copying files.

---

## 9. Deliverables & Files Created/Modified

### Backend Source Files (`backend/`)
* [`backend/config/app.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/config/app.php) — Application environment configuration.
* [`backend/config/database.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/config/database.php) — PDO singleton database connection manager.
* [`backend/models/User.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/models/User.php) — User domain entity.
* [`backend/models/EnergyData.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/models/EnergyData.php) — Energy data domain entity.
* [`backend/models/Prediction.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/models/Prediction.php) — Prediction domain entity.
* [`backend/services/UserService.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/services/UserService.php) — User business logic and auth verification.
* [`backend/services/EnergyDataService.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/services/EnergyDataService.php) — Energy data business logic, filtering, and CRUD.
* [`backend/services/PredictionService.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/services/PredictionService.php) — Prediction persistence foundation.
* [`backend/middleware/auth.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/middleware/auth.php) — Authentication and role authorization middleware.
* [`backend/utils/response.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/utils/response.php) — Standardized JSON response emitter.
* [`backend/utils/validation.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/utils/validation.php) — Input validation engine.
* [`backend/api/energy/index.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/api/energy/index.php) — Energy list and summary API.
* [`backend/api/energy/get.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/api/energy/get.php) — Single energy record API.
* [`backend/api/energy/create.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/api/energy/create.php) — Energy record creation API.
* [`backend/api/energy/update.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/api/energy/update.php) — Energy record update API.
* [`backend/api/energy/delete.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/api/energy/delete.php) — Energy record deletion API.
* [`backend/api/users/get.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/api/users/get.php) — User lookup API.
* [`backend/api/users/create.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/api/users/create.php) — User registration API.
* [`backend/api/predictions/index.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/api/predictions/index.php) — Prediction controller.

### Test Suites (`tests/`)
* [`tests/test_backend.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/tests/test_backend.php) — 33-assertion PHP unit and service test harness.
* [`tests/test_backend_api.py`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/tests/test_backend_api.py) — 10-test Pytest HTTP API test suite.

### Documentation Files (`docs/week-05/`)
* [`docs/week-05/backend_architecture.md`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs/week-05/backend_architecture.md) — Architectural design, pattern breakdown, and model specifications.
* [`docs/week-05/api_documentation.md`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs/week-05/api_documentation.md) — Comprehensive API reference manual with request/response samples.
* [`docs/week-05/testing.md`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs/week-05/testing.md) — Testing strategy, test execution logs, and regression results.
* [`docs/week-05/WEEK_05_REPORT.md`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs/week-05/WEEK_05_REPORT.md) — This milestone summary report.

---

## 10. What is Ready for Week 6

* **Backend API & Service Readiness:** The backend is ready to supply data to the web frontend (Week 6).
* **Endpoints Ready for UI Consumption:**
  * Summary metrics endpoint (`/api/energy/index.php?summary=1`) to power dashboard KPI cards.
  * Filtered records endpoint (`/api/energy/index.php`) to populate historical data tables.
  * CRUD endpoints ready for UI modal/form interaction.
  * User endpoints ready for login and profile session management.
* **Database State:** 24 continuous monthly records for `Hog_office_Betsy` ($11.48\text{ GWh}$ total) fully operational.
