# EnerVision — Defect Tracking & Bug Resolution Report (Week 13)

> **Document:** `docs/week-13/bug_report.md`  
> **System Name:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Milestone:** Release Candidate 1 (RC1) Quality Assurance  
> **Defect Summary:** 4 Defects Identified, 4 Resolved, 0 Unresolved  

---

## 1. Defect Summary Table

| Defect ID | Severity | Category | Target File(s) | Title | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **DEF-01** | Medium | UI / Usability | `dashboard.html`, `energy-data.html`, `reports.html` | Session identity DOM target IDs missing from top navbar and sidebar user card. | **FIXED & VERIFIED** |
| **DEF-02** | High | Security | `backend/utils/response.php`, `backend/api/**/*.php` | Potential information disclosure via raw exception messages in 500 API responses. | **FIXED & VERIFIED** |
| **DEF-03** | High | Security / Input Validation | `backend/api/predictions/index.php` | Type coercion `(int)$params['year']` bypassed integer validation on malformed strings. | **FIXED & VERIFIED** |
| **DEF-04** | Medium | Test Reliability | `tests/test_database.py` | Database schema test collision with active 2018 prediction records. | **FIXED & VERIFIED** |

---

## 2. Detailed Defect Reports & Resolutions

### Defect DEF-01: Session Identity DOM Target IDs Missing on Portal Pages

* **Severity:** Medium (Usability / State Consistency)
* **Priority:** P2
* **Component:** Presentation Layer (HTML Layouts)
* **Files Affected:**
  - `frontend/pages/dashboard.html`
  - `frontend/pages/energy-data.html`
  - `frontend/pages/reports.html`

#### Description & Symptoms:
In Week 12, dynamic session identity management was introduced in `frontend/js/app.js` (`setupUserSession()` and `applyUserToUI()`). The script looks for DOM element IDs:
- `sidebarUserName`, `sidebarUserEmail`, `sidebarUserAvatar`, `sidebarLogoutLink`
- `headerUserLabel`, `dropdownUserName`, `dropdownUserEmail`, `dropdownUserRole`, `menuLogoutBtn`

While these IDs were present in `predictions.html`, they were omitted from the static HTML markup of `dashboard.html`, `energy-data.html`, and `reports.html`. Consequently, when an authenticated administrator or analyst navigated between pages, the top navbar and sidebar user card fell back to static placeholder text (`Energy Analyst`, `analyst@enervision.local`) rather than reflecting the active session. Additionally, the sidebar badge for Predictions still read `Week 11` rather than `Integrated`.

#### Root Cause:
Markup drift across early HTML prototypes created before the dynamic authentication controller was implemented in Week 12.

#### Resolution:
Updated `dashboard.html`, `energy-data.html`, and `reports.html`:
1. Added missing IDs: `id="sidebarUserName"`, `id="sidebarUserEmail"`, `id="sidebarUserAvatar"`, `id="sidebarLogoutLink"` to the sidebar.
2. Added missing IDs: `id="headerUserLabel"`, `id="dropdownUserName"`, `id="dropdownUserEmail"`, `id="dropdownUserRole"`, `id="menuLogoutBtn"` to the top navbar.
3. Updated the Predictions sidebar link badge to `<span class="badge bg-success ev-nav-badge">Integrated</span>`.

#### Verification & Regression Test:
Automated test `tests/test_week_13_qa.py::test_qa_session_identity_dom_elements_present` verified all IDs across all 4 portal pages.

---

### Defect DEF-02: Information Disclosure via Raw Exception Messages in Public API Responses

* **Severity:** High (Security & Hardening)
* **Priority:** P1
* **Component:** Application Layer (REST Response Formatter & API Endpoints)
* **Files Affected:**
  - `backend/utils/response.php`
  - `backend/api/energy/index.php`
  - `backend/api/energy/create.php`
  - `backend/api/energy/get.php`
  - `backend/api/energy/update.php`
  - `backend/api/energy/delete.php`
  - `backend/api/energy/import.php`
  - `backend/api/predictions/index.php`
  - `backend/api/dashboard/index.php`
  - `backend/api/auth/login.php`
  - `backend/api/auth/me.php`

#### Description & Symptoms:
Several API endpoints caught `Throwable $e` and returned `Response::error(..., ['exception' => $e->getMessage()], 500)`. In the event of a database syntax error, driver connection failure, or filesystem permission exception, `$e->getMessage()` could disclose sensitive internal details such as MySQL database names, table column structures, internal file system paths, or database user names in the public HTTP response payload.

#### Root Cause:
Development-era exception pass-through was left active in the catch blocks rather than being sanitized for production release candidate readiness.

#### Resolution:
1. **Central Sanitization in `Response::error()`:** Enhanced `Response::error()` in `backend/utils/response.php` to automatically detect HTTP $500\text{+}$ status codes, intercept any `['exception']` key, write the full raw exception to `error_log()`, and remove it from the client payload:
   ```php
   if ($statusCode >= 500) {
       if (isset($errors['exception'])) {
           error_log('[EnerVision Server Exception Sanitized] ' . (is_string($errors['exception']) ? $errors['exception'] : json_encode($errors['exception'])));
           unset($errors['exception']);
           $errors['error_type'] = 'InternalServerError';
       }
   }
   ```
2. **Endpoint Catch Blocks:** Replaced raw exception concatenation across all API controllers with safe sanitized errors: `Response::error('Failed to process request.', ['error_type' => 'InternalServerError'], 500);`.

#### Verification & Regression Test:
Automated test `tests/test_week_13_qa.py::test_qa_no_internal_exception_disclosure_on_invalid_input` verified that triggering 500/400 errors returns clean JSON error structures without exposing raw PHP exception strings or SQL syntax.

---

### Defect DEF-03: Parameter Type Coercion Bypassed Integer Validation on Year Strings

* **Severity:** High (Security & Input Validation)
* **Priority:** P1
* **Component:** Application Layer (Prediction Controller)
* **File Affected:** `backend/api/predictions/index.php`

#### Description & Symptoms:
When submitting a prediction generation request, an attacker or malformed client could supply a year parameter with embedded shell characters or non-numeric suffixes (e.g. `{"year": "2018; cat /etc/passwd", "month": 1}`). Due to PHP's loose type coercion, `$year = isset($params['year']) ? (int)$params['year'] : null;` parsed the leading numeric characters as `2018`, completely bypassing input validation and proceeding to execute the forecast.

#### Root Cause:
Type casting `(int)$params['year']` was executed before verifying that the input conformed to strict integer format rules.

#### Resolution:
Refactored `backend/api/predictions/index.php` to execute strict server-side validation using `Validation::year()` and `Validation::month()` prior to any type casting:
```php
if ($isGenerate) {
    // Strict server-side input validation before type coercion
    $validator = new Validation();
    $validator->required('year', $params['year'] ?? null)
              ->year('year', $params['year'] ?? null)
              ->required('month', $params['month'] ?? null)
              ->month('month', $params['month'] ?? null);

    if (isset($params['periods'])) {
        if (!filter_var($params['periods'], FILTER_VALIDATE_INT) || (int)$params['periods'] < 1 || (int)$params['periods'] > 12) {
            $validator->addError('periods', 'Forecast horizon periods must be an integer between 1 and 12.');
        }
    }

    if (!$validator->isValid()) {
        Response::error('Invalid prediction generation parameters.', $validator->getFlattenedErrors(), 422);
    }

    // Safely cast validated numeric inputs
    $year = (int)$params['year'];
    $month = (int)$params['month'];
    $periods = isset($params['periods']) ? (int)$params['periods'] : 1;
    ...
```

#### Verification & Regression Test:
Automated test `tests/test_week_13_qa.py::test_qa_command_injection_defense_in_prediction` verified that submitting `'2018; cat /etc/passwd'` is rejected immediately with HTTP 422 Unprocessable Entity.

---

### Defect DEF-04: Database Schema Test Collision with Active 2018 Prediction Records

* **Severity:** Medium (Test Reliability / Isolation)
* **Priority:** P2
* **Component:** Quality Assurance Suite
* **File Affected:** `tests/test_database.py`

#### Description & Symptoms:
Running `pytest tests/test_database.py` produced an `IntegrityError (1062, "Duplicate entry 'Hog_office_Betsy-electricity-2018-1' for key 'unique_pred_building_meter_year_month'")`. In Week 4, test 8 (`test_predictions_table_read_write`) inserted a raw sample prediction for year 2018 without handling existing rows. Once real predictions for 2018 were populated by subsequent integration tests, running `test_database.py` failed due to the unique key constraint added in Week 11.

#### Root Cause:
Hardcoded test year 2018 overlapped with active production model forecasting years.

#### Resolution:
Updated `tests/test_database.py` to use year `2099` for temporary DDL schema insertion and verified that it deletes any temporary test records before and after execution:
```python
def test_predictions_table_read_write(db_conn):
    """Test 8: Verify predictions table can insert, select, and delete future forecast schema."""
    with db_conn.cursor() as cursor:
        cursor.execute("DELETE FROM predictions WHERE prediction_year = 2099;")
        cursor.execute("""
            INSERT INTO predictions 
                (building_id, meter_id, prediction_date, prediction_month, prediction_year, predicted_consumption_kwh, model_name, model_version, notes)
            VALUES 
                ('Hog_office_Betsy', 'electricity', '2099-01-01', 1, 2099, 482500.50, 'RandomForestRegressor', 'v1.0.0-draft', 'Pytest test forecast');
        """)
        ...
```

#### Verification & Regression Test:
`pytest tests/test_database.py -v` now passes 8 of 8 tests cleanly in $0.23\text{ seconds}$.

