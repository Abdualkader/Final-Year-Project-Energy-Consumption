# EnerVision — Backend Architecture Specification

> **System Name:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Milestone:** Week 5 of 14  
> **Backend Architecture:** Native Three-Layer Clean MVC / Service Pattern  
> **Language / Runtime:** PHP 8.2+ (OOP, Typed Properties, Strict Typing)  
> **Database Mechanism:** PDO (Prepared Statements, Native Prepares, UTF-8 MB4)  

---

## 1. Architectural Overview & Design Pattern

EnerVision adopts a **Clean Three-Layer Monolith** pattern designed specifically to satisfy university graduation project standards while adhering to professional software engineering best practices:
1. **Separation of Concerns:** Business logic, data persistence, input validation, and HTTP serialization are separated into distinct modules.
2. **Framework-Free Simplicity:** Avoids external heavyweight dependencies or framework churn (e.g., Laravel, Symfony) while preserving modern object-oriented principles.
3. **Database Security First:** 100% of SQL queries utilize parameterized PDO prepared statements with native engine preparation (`PDO::ATTR_EMULATE_PREPARES => false`), completely eliminating SQL injection vectors.
4. **Data Integrity & Provenance:** Energy records strictly interface with the authentic 24-month Building Data Genome Project 2 (BDG2) dataset (`Hog_office_Betsy`) imported in Week 4.

---

## 2. Directory Layout & Module Responsibilities

```
backend/
├── config/
│   ├── app.php               # Environment configuration, timezone, building defaults
│   └── database.php          # Reusable PDO database connection manager (singleton/factory)
├── models/
│   ├── User.php              # User domain entity & attribute mapping
│   ├── EnergyData.php        # Energy consumption domain entity & hydration
│   └── Prediction.php        # Machine learning prediction domain entity
├── services/
│   ├── UserService.php       # User queries, registration, and BCrypt credential verification
│   ├── EnergyDataService.php # Energy data queries, filtering, aggregation, and CRUD
│   └── PredictionService.php # Prediction table access and retrieval foundation
├── middleware/
│   └── auth.php              # Session management, authentication guards, and role enforcement
├── utils/
│   ├── validation.php        # Declarative input validation engine & error collection
│   └── response.php          # Standardized JSON response emitter (success/error envelopes)
└── api/
    ├── energy/
    │   ├── index.php         # GET: List, filter (year, month, range), and summary metrics
    │   ├── get.php           # GET: Retrieve single energy record by ID
    │   ├── create.php        # POST: Create new monthly energy record
    │   ├── update.php        # POST/PUT: Update existing energy record
    │   └── delete.php        # POST/DELETE: Delete energy record
    ├── users/
    │   ├── get.php           # GET: Retrieve user(s) with password hash masking
    │   └── create.php        # POST: Register new user with hashed password
    └── predictions/
        └── index.php         # GET/POST: Prediction retrieval and future model storage
```

---

## 3. Database Connection Tier (`backend/config/`)

The database tier is centralized in [`backend/config/database.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/config/database.php):

* **Singleton Connection Pattern:** A single PDO instance is instantiated per request lifecycle via `Database::getConnection()`, reducing MySQL connection overhead.
* **Environment Configuration:** Reads connection parameters (`DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASS`) with fallback to local XAMPP defaults (`127.0.0.1:3306`, `enervision`, `root`, `""`).
* **Exception Error Mode:** Configured with `PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION` so that database failures trigger standard `PDOException` instances that can be caught and handled safely.
* **Native Prepared Statements:** `PDO::ATTR_EMULATE_PREPARES => false` forces the database engine to parse SQL statements and parameter bindings in separate communication packets.
* **UTF-8 MB4 Support:** Enforces 4-byte UTF-8 encoding across all connections via `SET NAMES utf8mb4 COLLATE utf8mb4_unicode_ci`.
* **Credential Isolation:** Internal database connection errors are logged via `error_log()` without leaking server credentials or SQL syntax to API consumers.

---

## 4. Domain Models (`backend/models/`)

Domain models represent application records with typed properties and bidirectional array hydration:

1. **`User`:**
   * Properties: `id`, `name`, `email`, `password`, `role`, `created_at`, `updated_at`.
   * Security: `toArray(bool $includePassword = false)` automatically strips cryptographic password hashes from API representations by default.
2. **`EnergyData`:**
   * Properties: `id`, `building_id`, `meter_id`, `record_date`, `month`, `year`, `consumption_kwh`, `mean_hourly_kwh`, `peak_demand_kwh`, `min_hourly_kwh`, `std_hourly_kwh`, `hours_count`, `time_index`, `created_at`.
   * Preserves authentic statistics (peak load, mean load, base load, standard deviation, time index).
3. **`Prediction`:**
   * Properties: `id`, `building_id`, `meter_id`, `prediction_date`, `prediction_month`, `prediction_year`, `predicted_consumption_kwh`, `model_name`, `model_version`, `notes`, `created_at`.

---

## 5. Service Layer (`backend/services/`)

The Service Layer encapsulates all business rules, mathematical aggregations, and database transactions:

### 5.1 `EnergyDataService`
* **Query & Filter Methods:**
  * `getAll(?string $buildingId, ?string $meterId, string $sortOrder = 'ASC')`: Chronological or reverse-chronological retrieval.
  * `getByYear(int $year)`: Monthly series for a single year (12 observations).
  * `getByMonth(int $month, ?int $year)`: Seasonal comparison across years.
  * `getByDateRange(string $start, string $end)`: Arbitrary time window extraction.
  * `getByYearRange(int $startYear, int $endYear)`: Multi-year window extraction.
* **Analytical Metrics:**
  * `getSummaryMetrics(?int $year, ?string $buildingId)`: Executes SQL aggregate functions (`COUNT`, `SUM`, `AVG`, `MIN`, `MAX`) returning:
    * Total record count ($24$ months).
    * Total cumulative consumption ($11,475,365.26\text{ kWh}$).
    * Average monthly consumption ($478,140.22\text{ kWh}$).
    * Minimum monthly consumption ($202,201.65\text{ kWh}$).
    * Maximum monthly consumption ($1,002,230.32\text{ kWh}$).
    * Highest peak demand ($2,522.58\text{ kW}$).
* **CRUD Engine:**
  * `create(array $data)`: Validates input, prevents duplicate months, computes automatic time index and hours count defaults, and inserts.
  * `update(int $id, array $data)`: Checks existing record, prevents collision with other months, and updates.
  * `delete(int $id)`: Validates record existence and deletes safely.

### 5.2 `UserService`
* `findByEmail(string $email)`: Secure lookup with prepared statement.
* `findById(int $id)`: Primary key lookup.
* `emailExists(string $email, ?int $excludeId)`: Collision check for registrations and profile updates.
* `create(array $data)`: Validates format, enforces minimum password length (8 characters), hashes via `password_hash($raw, PASSWORD_BCRYPT, ['cost' => 10])`.
* `verifyCredentials(string $email, string $password)`: Timing-safe validation via `password_verify()`.

### 5.3 `PredictionService`
* Prepared foundation for upcoming ML integration (Week 7+):
  * `getAll()`, `getByYear()`, `getById()`, `savePrediction()`, `delete()`.

---

## 6. Utilities & Middleware

### 6.1 `Validation` (`backend/utils/validation.php`)
* Fluently validates required fields, integer IDs, email format, calendar month ($1–12$), calendar year ($2000–2100$), date strings (`YYYY-MM-DD`), non-negative consumption ($0 \le \text{kWh} \le 10,000,000$), string lengths, and whitelist choices.
* Supports dual request decoding: automatically detects and parses JSON request payloads (`application/json`) as well as standard HTTP form posts (`$_POST`).

### 6.2 `Response` (`backend/utils/response.php`)
* Formats responses into standardized envelopes:
  * **Success:** `{"success": true, "message": "...", "data": ...}` with appropriate HTTP status codes (200 OK, 201 Created).
  * **Error:** `{"success": false, "message": "...", "errors": [...]}` with standard HTTP error codes (400, 401, 403, 404, 405, 422, 500).

### 6.3 `AuthMiddleware` (`backend/middleware/auth.php`)
* Sets secure session cookie directives (`HttpOnly`, `SameSite=Lax`, `use_only_cookies`).
* Provides authentication guards (`requireAuth()`, `requireRole('admin')`) and session controllers (`login()`, `logout()`, `user()`).
