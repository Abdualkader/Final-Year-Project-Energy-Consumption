# EnerVision — Comprehensive Security & Vulnerability Audit (Week 13)

> **Document:** `docs/week-13/security_checks.md`  
> **System Name:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Milestone:** Release Candidate 1 (RC1) Quality Assurance  
> **Audit Status:** All Verified High & Medium Security Controls Passed  

---

## 1. Executive Summary & Security Posture

In accordance with Section 8 of the Week 13 prompt and the project's Prime Directives, an exhaustive security review of the EnerVision monolithic application was conducted. The application's architecture was systematically audited across 7 vulnerability domains:

1. SQL Injection Prevention & Prepared Statements
2. Command Injection Immunity in Python Subprocess Bridge
3. Information Disclosure & Error Sanitization
4. Password Hashing & Credential Protection
5. Session Management & Cookie Hardening
6. File Upload & CSV Ingestion Security
7. HTTP Method Enforcement & Routing Controls

> [!NOTE]
> This review documents the specific security checks, static code inspections, and automated penetration tests performed internally for the academic graduation project. It does not represent an accredited external third-party penetration test.

---

## 2. Vulnerability Assessment & Hardening Analysis

### 2.1 SQL Injection Prevention

* **Audit Methodology:** Audited all SQL statements across `backend/services/` (`EnergyDataService.php`, `PredictionService.php`, `UserService.php`, `CsvImportService.php`) and API controllers.
* **Architecture Standard:** 100% of dynamic queries use PDO prepared statements with parameter binding:
  ```php
  $stmt = $this->pdo->prepare('SELECT * FROM energy_data WHERE building_id = :building_id AND year = :year');
  $stmt->execute([':building_id' => $buildingId, ':year' => $year]);
  ```
* **Order By Hardening:** Where dynamic sorting is permitted, inputs are strictly whitelisted to known literals (`'ASC'` or `'DESC'`) and never concatenated from untrusted query strings:
  ```php
  $sortOrder = strtoupper($sortOrder) === 'DESC' ? 'DESC' : 'ASC';
  ```
* **Automated Penetration Test:** Test `tests/test_week_13_qa.py::test_qa_sql_injection_defense` injected `' OR '1'='1` into `building_id`. The database treated the string as a literal building ID and returned 0 records safely without throwing syntax errors or dumping unauthorized records.

---

### 2.2 Command Injection Immunity in PHP–Python Bridge

* **Vulnerability Context:** Monolithic applications bridging PHP and Python frequently use unsafe functions like `exec("python predict.py --year $year")`, which are vulnerable to shell metacharacter injection (`&`, `;`, `|`).
* **Architecture Standard:** EnerVision uses `proc_open` with a dedicated bidirectional descriptor table:
  ```php
  $descriptors = [
      0 => ['pipe', 'r'], // STDIN
      1 => ['pipe', 'w'], // STDOUT
      2 => ['pipe', 'w']  // STDERR
  ];
  $process = proc_open($cmd, $descriptors, $pipes, $projectRoot);
  ```
* **Payload Streaming:** Request parameters are encoded as JSON and written directly to the process STDIN stream. They are **never** passed as command-line arguments.
* **Server-Side Validation Guard (DEF-03 Resolution):** `backend/api/predictions/index.php` validates that `year` and `month` are strictly valid integers between allowed ranges ($2000\text{–}2100$ and $1\text{–}12$) using `filter_var(..., FILTER_VALIDATE_INT)` before any processing occurs.
* **Automated Penetration Test:** Test `tests/test_week_13_qa.py::test_qa_command_injection_defense_in_prediction` submitted `'2018; cat /etc/passwd'`. The input was rejected immediately by the validation engine with HTTP 422 Unprocessable Entity, preventing process execution.

---

### 2.3 Information Disclosure & Error Sanitization

* **Vulnerability Context:** Uncaught exceptions and database connection failures can disclose local filesystem directories, database schemas, and stack traces to clients.
* **Hardening Implementation (DEF-02 Resolution):**
  1. `Response::error()` in `backend/utils/response.php` automatically intercepts any 500-level error containing raw exception details. It logs the full diagnostic string to the server error log (`error_log`) while removing the `['exception']` key from the client payload.
  2. All API endpoint catch blocks catch `Throwable $e` and return sanitized messages:
     ```php
     } catch (Throwable $e) {
         error_log('[EnerVision API Error] ' . $e->getMessage());
         Response::error('Failed to process request.', ['error_type' => 'InternalServerError'], 500);
     }
     ```
* **Automated Penetration Test:** Test `tests/test_week_13_qa.py::test_qa_no_internal_exception_disclosure_on_invalid_input` verified that triggering errors never returns raw exception messages, stack traces, or SQL snippets.

---

### 2.4 Password Hashing & Credential Security

* **Hashing Algorithm:** BCrypt (`PASSWORD_BCRYPT`) with default algorithmic cost 10:
  ```php
  $hash = password_hash($password, PASSWORD_BCRYPT, ['cost' => 10]);
  ```
* **Verification:** `password_verify($password, $user->password)` validates credentials in constant time to prevent timing attacks.
* **Credential Masking:** The `User` domain model excludes the password hash from its default serialization:
  ```php
  public function toArray(bool $includePassword = false): array
  ```
  API responses (e.g. `login.php`, `users/get.php`, `auth/me.php`) never return password hashes to the browser or API clients.

---

### 2.5 Session Management & Cookie Hardening

* **Session Storage:** Server-side native PHP sessions (`$_SESSION`) stored securely on the web host.
* **Cookie Flags:** `AuthMiddleware::startSession()` configures hardened cookie parameters before session startup:
  - `session.cookie_httponly = 1`: Blocks client-side JavaScript access via `document.cookie` (mitigating XSS session theft).
  - `session.cookie_samesite = Lax`: Restricts cross-site request cookie transmission (mitigating CSRF).
  - `session.use_only_cookies = 1`: Disallows session ID transmission via URL query strings (mitigating session fixation).
* **Session Termination:** Calling `auth/logout.php` invokes `AuthMiddleware::logout()`, which clears `$_SESSION`, expires the session cookie with a timestamp 42,000 seconds in the past, and calls `session_destroy()`.

---

### 2.6 File Upload & Ingestion Security

* **MIME Type Inspection:** Uploaded files must match one of the whitelisted MIME types:
  ```php
  private const ALLOWED_MIME_TYPES = [
      'text/csv', 'text/plain', 'application/csv',
      'text/comma-separated-values', 'application/vnd.ms-excel', 'text/x-csv'
  ];
  ```
* **Extension Validation:** The file extension must strictly be `.csv` (case-insensitive).
* **Payload Size Cap:** Enforces a 5 MB maximum file size limit (`5,242,880 bytes`).
* **Upload Cleanup:** The temporary upload file (`$_FILES['file']['tmp_name']`) is unlinked immediately after ingestion to prevent disk bloat.
* **Raw Data Protection:** Ingestion only inserts into MySQL; it never writes to or alters files in `data/raw/` or `data/processed/`.

---

### 2.7 HTTP Method Enforcement

* **Strict Verb Whitelisting:** Every endpoint inspects `$_SERVER['REQUEST_METHOD']`:
  - `auth/login.php`: Accepts `POST` only; other methods return HTTP 405.
  - `auth/logout.php`: Accepts `POST` only; other methods return HTTP 405.
  - `energy/import.php`: Accepts `POST` multipart only; other methods return HTTP 405.
  - `energy/create.php`, `update.php`: Accept `POST` / `PUT` only; other methods return HTTP 405.
  - `energy/delete.php`: Accepts `POST` / `DELETE` only; other methods return HTTP 405.
* **Automated Penetration Test:** Test `tests/test_week_13_qa.py::test_qa_http_method_not_allowed` verified that issuing `PUT` to `login.php` or `GET` to `import.php` returns HTTP 405 Method Not Allowed.

---

## 3. Summary of Security Checks Matrix

| Vulnerability Type | Risk Level | Mitigation Mechanism | Verification Test | Status |
| :--- | :--- | :--- | :--- | :--- |
| **SQL Injection** | Critical | PDO prepared statements with bound parameters; whitelisted sort orders | `test_qa_sql_injection_defense` | **SECURED** |
| **Command Injection** | Critical | `proc_open` STDIN JSON streaming; strict integer validation | `test_qa_command_injection_defense_in_prediction` | **SECURED** |
| **Information Disclosure** | High | Sanitized 500 error envelopes; exception masking; server logging | `test_qa_no_internal_exception_disclosure_on_invalid_input` | **SECURED** |
| **Weak Password Storage** | High | BCrypt password hashing (cost 10); constant-time verification | `test_users_table_structure_and_security` | **SECURED** |
| **Session Hijacking** | Medium | HttpOnly, SameSite=Lax, Use-Only-Cookies session settings | `test_qa_authentication_lifecycle` | **SECURED** |
| **Malicious File Upload** | Medium | MIME checking, extension whitelist (`.csv`), 5MB size limit | `tests/test_csv_import.php` (Suite 1) | **SECURED** |
| **HTTP Verb Tampering** | Low | Explicit `$_SERVER['REQUEST_METHOD']` checks returning 405 | `test_qa_http_method_not_allowed` | **SECURED** |

