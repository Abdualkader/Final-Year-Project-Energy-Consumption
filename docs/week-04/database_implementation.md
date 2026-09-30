# EnerVision — Database Implementation & Architecture Specification

> **System Name:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Milestone:** Week 4 of 14  
> **Database Engine:** MySQL 8.0+ / MariaDB 10.4+ (InnoDB Engine)  
> **Character Set:** `utf8mb4`  
> **Collation:** `utf8mb4_unicode_ci`  
> **Default Database Name:** `enervision`  

---

## 1. Overview & Architectural Role

The **EnerVision** MySQL database provides the persistent data tier for the system's Three-Layer Monolith architecture. It stores:
1. System user credentials, administrative roles, and audit timestamps.
2. Historical building-level monthly energy-consumption records derived from the Building Data Genome Project 2 (BDG2).
3. Machine-learning model predictions and forecast records.
4. Metadata and summaries for generated energy analytics reports.

All tables are created using the **InnoDB** storage engine to guarantee ACID transaction compliance, strict foreign key enforcement, and row-level locking.

---

## 2. Entity-Relationship Model (ERD)

```mermaid
erDiagram
    USERS ||--o{ REPORTS : "creates / generates"
    USERS {
        int id PK
        varchar name
        varchar email UK
        varchar password
        enum role
        datetime created_at
        datetime updated_at
    }

    ENERGY_DATA {
        int id PK
        varchar building_id
        varchar meter_id
        date record_date
        tinyint month
        smallint year
        decimal consumption_kwh
        decimal mean_hourly_kwh
        decimal peak_demand_kwh
        decimal min_hourly_kwh
        decimal std_hourly_kwh
        smallint hours_count
        smallint time_index
        datetime created_at
    }

    PREDICTIONS {
        int id PK
        varchar building_id
        varchar meter_id
        date prediction_date
        tinyint prediction_month
        smallint prediction_year
        decimal predicted_consumption_kwh
        varchar model_name
        varchar model_version
        text notes
        datetime created_at
    }

    REPORTS {
        int id PK
        varchar building_id
        varchar report_title
        varchar report_type
        date start_date
        date end_date
        text summary_text
        int created_by FK
        datetime created_at
    }
```

---

## 3. Data Dictionary & Table Specifications

### 3.1 `users` Table
Stores authenticated system actors (administrators and analysts). Passwords are never stored in plaintext and are hashed using the standard PHP `password_hash()` algorithm (BCrypt with cost 10).

| Column Name | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `INT UNSIGNED` | `AUTO_INCREMENT`, `PRIMARY KEY` | Unique surrogate user identifier |
| `name` | `VARCHAR(100)` | `NOT NULL` | Full display name of the user |
| `email` | `VARCHAR(150)` | `NOT NULL`, `UNIQUE` | User login email address |
| `password` | `VARCHAR(255)` | `NOT NULL` | Secure BCrypt cryptographic password hash |
| `role` | `ENUM('admin', 'user')` | `NOT NULL DEFAULT 'user'` | Access control authorization tier |
| `created_at` | `DATETIME` | `NOT NULL DEFAULT CURRENT_TIMESTAMP` | Account creation timestamp |
| `updated_at` | `DATETIME` | `NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP` | Last profile update timestamp |

* **Indexes:**
  * `PRIMARY KEY (id)`
  * `UNIQUE KEY uq_users_email (email)`

---

### 3.2 `energy_data` Table
Stores the official, cleaned, monthly aggregated energy consumption observations for the selected building. Designed to hold authentic aggregated meter data from Week 3 with zero data fabrication.

| Column Name | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `INT UNSIGNED` | `AUTO_INCREMENT`, `PRIMARY KEY` | Unique record primary key |
| `building_id` | `VARCHAR(100)` | `NOT NULL` | Building identifier (`Hog_office_Betsy`) |
| `meter_id` | `VARCHAR(50)` | `NOT NULL DEFAULT 'electricity'` | Utility meter type (`electricity`) |
| `record_date` | `DATE` | `NOT NULL` | First day of the observation month (`YYYY-MM-01`) |
| `month` | `TINYINT UNSIGNED` | `NOT NULL` (1–12) | Calendar month index (1 for Jan, 12 for Dec) |
| `year` | `SMALLINT UNSIGNED`| `NOT NULL` (2016–2017) | Calendar year |
| `consumption_kwh` | `DECIMAL(14, 3)` | `NOT NULL` | Total monthly electrical energy consumed ($\text{kWh}$) |
| `mean_hourly_kwh` | `DECIMAL(10, 3)` | `NULL DEFAULT NULL` | Average hourly consumption during month ($\text{kWh}$) |
| `peak_demand_kwh` | `DECIMAL(10, 3)` | `NULL DEFAULT NULL` | Maximum observed hourly peak load ($\text{kW}$) |
| `min_hourly_kwh` | `DECIMAL(10, 3)` | `NULL DEFAULT NULL` | Minimum observed hourly base load ($\text{kW}$) |
| `std_hourly_kwh` | `DECIMAL(10, 3)` | `NULL DEFAULT NULL` | Standard deviation of hourly readings |
| `hours_count` | `SMALLINT UNSIGNED`| `NULL DEFAULT NULL` | Total valid hourly records in month (720–744) |
| `time_index` | `SMALLINT UNSIGNED`| `NULL DEFAULT NULL` | Monotonic sequential month counter ($0$ to $23$) |
| `created_at` | `DATETIME` | `NOT NULL DEFAULT CURRENT_TIMESTAMP` | Database insertion timestamp |

* **Constraints:**
  * `PRIMARY KEY (id)`
  * `UNIQUE KEY uq_building_meter_year_month (building_id, meter_id, year, month)`: Guarantees no duplicate monthly records can exist for a given meter.
* **Indexes:**
  * `KEY idx_building_meter_date (building_id, meter_id, record_date)`: Accelerates chronological time-series filtering.
  * `KEY idx_year_month (year, month)`: Accelerates seasonal aggregation and reporting queries.

---

### 3.3 `predictions` Table
Dedicated schema for storing machine-learning forecasts produced in upcoming weeks (Week 7+).

| Column Name | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `INT UNSIGNED` | `AUTO_INCREMENT`, `PRIMARY KEY` | Prediction record identifier |
| `building_id` | `VARCHAR(100)` | `NOT NULL` | Building identifier target |
| `meter_id` | `VARCHAR(50)` | `NOT NULL DEFAULT 'electricity'` | Meter identifier target |
| `prediction_date` | `DATE` | `NOT NULL` | First day of predicted month (`YYYY-MM-01`) |
| `prediction_month` | `TINYINT UNSIGNED` | `NOT NULL` (1–12) | Forecast calendar month |
| `prediction_year` | `SMALLINT UNSIGNED`| `NOT NULL` | Forecast calendar year |
| `predicted_consumption_kwh` | `DECIMAL(14, 3)` | `NOT NULL` | Model predicted consumption ($\text{kWh}$) |
| `model_name` | `VARCHAR(100)` | `NOT NULL` | Name of the ML algorithm (e.g., `RandomForestRegressor`) |
| `model_version` | `VARCHAR(50)` | `NOT NULL DEFAULT 'v1.0.0'` | Model artifact/hyperparameter release version |
| `notes` | `TEXT` | `NULL DEFAULT NULL` | Evaluation metrics or model execution notes |
| `created_at` | `DATETIME` | `NOT NULL DEFAULT CURRENT_TIMESTAMP` | Prediction generation timestamp |

* **Constraints & Indexes:**
  * `PRIMARY KEY (id)`
  * `KEY idx_predictions_building_date (building_id, prediction_date)`: Fast query for predicted time-series overlays.

---

### 3.4 `reports` Table
Stores report definitions, analytical summaries, and metadata generated by users.

| Column Name | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `INT UNSIGNED` | `AUTO_INCREMENT`, `PRIMARY KEY` | Report primary key |
| `building_id` | `VARCHAR(100)` | `NOT NULL` | Building identifier subject |
| `report_title` | `VARCHAR(200)` | `NOT NULL` | Human-readable title of the report |
| `report_type` | `VARCHAR(50)` | `NOT NULL DEFAULT 'monthly_summary'` | Classification (e.g., `baseline`, `audit`, `forecast`) |
| `start_date` | `DATE` | `NOT NULL` | Evaluation window start date |
| `end_date` | `DATE` | `NOT NULL` | Evaluation window end date |
| `summary_text` | `TEXT` | `NULL DEFAULT NULL` | Markdown or text analytical summary |
| `created_by` | `INT UNSIGNED` | `NULL DEFAULT NULL` | Foreign key referencing `users.id` |
| `created_at` | `DATETIME` | `NOT NULL DEFAULT CURRENT_TIMESTAMP` | Report creation timestamp |

* **Constraints & Foreign Keys:**
  * `PRIMARY KEY (id)`
  * `CONSTRAINT fk_reports_created_by FOREIGN KEY (created_by) REFERENCES users (id) ON DELETE SET NULL ON UPDATE CASCADE`
* **Indexes:**
  * `KEY idx_reports_building (building_id)`
  * `KEY idx_reports_created_by (created_by)`

---

## 4. Reproducible Schema & Seeding Process

### 4.1 Schema Creation
The database and tables are provisioned via [`database/schema.sql`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/database/schema.sql):

```powershell
Get-Content database/schema.sql | & "C:\xampp\mysql\bin\mysql.exe" -u root
```

### 4.2 Automated Seeding Pipeline
The seeding script [`database/seeds/seed_database.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/database/seeds/seed_database.php) executes the following tasks:
1. Connects to MySQL via PHP PDO with strict exception handling and UTF-8 MB4 encoding.
2. Seeds initial administrative (`admin@enervision.local`) and standard (`analyst@enervision.local`) user accounts with BCrypt-hashed passwords (`AdminPassword123!` and `UserPassword123!`).
3. Reads the authentic Week 3 monthly energy dataset directly from [`data/processed/monthly_energy_consumption.csv`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/data/processed/monthly_energy_consumption.csv).
4. Inserts all 24 monthly records using PDO prepared statements within a single ACID transaction.
5. Populates the baseline report metadata in `reports` linked to the administrator account via foreign key.
6. Automatically generates a standalone SQL seed dump at [`database/seeds/seed_data.sql`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/database/seeds/seed_data.sql) for reproducible imports without running PHP.

Execution command:
```powershell
& "C:\xampp\php\php.exe" database/seeds/seed_database.php
```

---

## 5. Verification & Testing

The database implementation is tested across two independent verification suites:

1. **PHP PDO Test Suite (`tests/test_database.php`):**
   * Verifies PDO connection parameters, character sets, and transaction handling.
   * Verifies table existence and column constraints.
   * Verifies BCrypt hash validation via `password_verify()`.
   * Verifies energy data exact sum ($11,475,365.26\text{ kWh}$) and 24-record count.
   * Confirms `UNIQUE` key duplicate rejection.
   * Confirms `FOREIGN KEY` referential integrity rejection.
   * **Result:** 11/11 Passed.

2. **Pytest Suite (`tests/test_database.py`):**
   * Connects via `PyMySQL` and validates table definitions, column types, and indexes.
   * Confirms chronological date coverage (`2016-01-01` to `2017-12-01`).
   * Validates min, max, avg monthly consumption values against raw BDG2 outputs.
   * Tests dynamic insert/select/delete operations on `predictions` table.
   * **Result:** 8/8 Passed.
