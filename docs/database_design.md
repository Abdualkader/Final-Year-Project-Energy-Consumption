# EnerVision — Relational Database Design & Schema Specification

> **Document:** `docs/database_design.md`  
> **System Name:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Target DBMS:** MySQL 8.0+ / MariaDB 10.4+ (InnoDB Engine)  
> **Character Set & Collation:** `utf8mb4` / `utf8mb4_unicode_ci`  
> **Milestone:** Final Graduation Release (Week 14)  

---

## 1. Database Architecture & Design Rationale

The persistence layer of EnerVision is built on MySQL 8.0 using the **InnoDB storage engine**. The database architecture is designed according to Third Normal Form (3NF) principles while accommodating high-performance aggregate time-series queries for facility energy analytics.

### Key Architectural Decisions:
1. **InnoDB Storage Engine:**
   - Enforces full ACID transaction compliance (Atomicity, Consistency, Isolation, Durability).
   - Guarantees row-level locking for concurrent API reads and batch prediction upserts.
   - Provides foreign key constraint enforcement with cascade/set null rules.
2. **UTF-8 Multibyte Character Encoding (`utf8mb4`):**
   - Supports the complete Unicode character set, ensuring safe storage of international user names, localized notes, and special symbols.
3. **Fixed-Point High-Precision Decimals:**
   - Energy consumption metrics (`consumption_kwh`, `predicted_consumption_kwh`) use `DECIMAL(14, 3)`, storing exact watt-hour precision ($0.001\text{ kWh}$) up to $99,999,999,999.999\text{ kWh}$ without floating-point IEEE-754 rounding drift.
4. **Natural Composite Keys for Time-Series Integrity:**
   - The logical identity of an energy record or forecast is defined by the quadruple `(building_id, meter_id, year, month)`. Enforcing this via unique composite indexes guarantees that duplicate monthly observations can never be inserted.

---

## 2. Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    users ||--o{ reports : "generates / owns"
    users {
        int id PK
        varchar(100) name
        varchar(150) email UK
        varchar(255) password
        enum role "admin, user"
        timestamp created_at
        timestamp updated_at
    }

    energy_data {
        int id PK
        varchar(100) building_id
        varchar(50) meter_id
        date record_date
        tinyint_unsigned month
        smallint_unsigned year
        decimal(14_3) consumption_kwh
        decimal(10_3) mean_hourly_kwh
        decimal(10_3) peak_demand_kwh
        decimal(10_3) min_hourly_kwh
        decimal(10_3) std_hourly_kwh
        smallint_unsigned hours_count
        tinyint_unsigned time_index
        timestamp created_at
    }

    predictions {
        int id PK
        varchar(100) building_id
        varchar(50) meter_id
        date prediction_date
        tinyint_unsigned prediction_month
        smallint_unsigned prediction_year
        decimal(14_3) predicted_consumption_kwh
        varchar(100) model_name
        varchar(50) model_version
        text notes
        timestamp created_at
    }

    reports {
        int id PK
        varchar(100) building_id
        varchar(150) report_title
        varchar(50) report_type
        date start_date
        date end_date
        text summary_text
        int created_by FK
        timestamp created_at
    }
```

---

## 3. Detailed Data Dictionary

### 3.1 Table: `users`
Manages system authentication credentials, access rights, and audit identities.

| Column | Data Type | Nullable | Default | Constraints & Description |
| :--- | :--- | :---: | :---: | :--- |
| `id` | `INT` | NO | *Auto* | Primary Key (Surrogate Identity) |
| `name` | `VARCHAR(100)` | NO | None | User's full display name |
| `email` | `VARCHAR(150)` | NO | None | Unique constraint; system login identifier |
| `password` | `VARCHAR(255)` | NO | None | BCrypt (`$2y$10$...`) cryptographic hash string |
| `role` | `ENUM('admin','user')`| NO | `'user'` | Role-based authorization gatekeeper |
| `created_at` | `TIMESTAMP` | NO | `CURRENT_TIMESTAMP` | Account registration timestamp |
| `updated_at` | `TIMESTAMP` | NO | `CURRENT_TIMESTAMP` | Last profile modification timestamp (auto-update) |

**Indexes:**
* `PRIMARY KEY (`id`)`
* `UNIQUE KEY (`email`)`
* `INDEX idx_users_role (`role`)`

---

### 3.2 Table: `energy_data`
Stores verified historical monthly electricity consumption records derived directly from the Building Data Genome Project 2 (BDG2).

| Column | Data Type | Nullable | Default | Constraints & Description |
| :--- | :--- | :---: | :---: | :--- |
| `id` | `INT` | NO | *Auto* | Primary Key |
| `building_id` | `VARCHAR(100)` | NO | None | Facility identifier (`Hog_office_Betsy`) |
| `meter_id` | `VARCHAR(50)` | NO | `'electricity'` | Sensor meter type |
| `record_date` | `DATE` | NO | None | First day of observation month (`YYYY-MM-01`) |
| `month` | `TINYINT UNSIGNED` | NO | None | Calendar month ($1$ to $12$) |
| `year` | `SMALLINT UNSIGNED`| NO | None | Calendar year ($2016$, $2017$) |
| `consumption_kwh` | `DECIMAL(14,3)` | NO | None | Cumulative monthly energy consumption ($\text{kWh}$) |
| `mean_hourly_kwh` | `DECIMAL(10,3)` | YES | `NULL` | Average hourly electrical load ($\text{kW}$) |
| `peak_demand_kwh` | `DECIMAL(10,3)` | YES | `NULL` | Maximum recorded hourly demand in month ($\text{kW}$) |
| `min_hourly_kwh` | `DECIMAL(10,3)` | YES | `NULL` | Base-load minimum hourly demand ($\text{kW}$) |
| `std_hourly_kwh` | `DECIMAL(10,3)` | YES | `NULL` | Standard deviation of hourly load profiles |
| `hours_count` | `SMALLINT UNSIGNED`| NO | `720` | Total hours aggregated in month ($672$ to $744$) |
| `time_index` | `TINYINT UNSIGNED` | NO | None | Sequential time step ($1$ to $24$) |
| `created_at` | `TIMESTAMP` | NO | `CURRENT_TIMESTAMP` | Ingestion timestamp |

**Indexes & Constraints:**
* `PRIMARY KEY (`id`)`
* `UNIQUE KEY unique_building_meter_year_month (`building_id`, `meter_id`, `year`, `month`)`
* `INDEX idx_energy_building_meter (`building_id`, `meter_id`)`
* `INDEX idx_energy_record_date (`record_date`)`
* `INDEX idx_energy_year_month (`year`, `month`)`

---

### 3.3 Table: `predictions`
Stores forward-looking energy consumption estimates generated by the Python scientific prediction module.

| Column | Data Type | Nullable | Default | Constraints & Description |
| :--- | :--- | :---: | :---: | :--- |
| `id` | `INT` | NO | *Auto* | Primary Key |
| `building_id` | `VARCHAR(100)` | NO | None | Target building identifier |
| `meter_id` | `VARCHAR(50)` | NO | `'electricity'` | Target meter identifier |
| `prediction_date` | `DATE` | NO | None | Target month start date (`YYYY-MM-01`) |
| `prediction_month`| `TINYINT UNSIGNED` | NO | None | Forecast target month ($1$ to $12$) |
| `prediction_year` | `SMALLINT UNSIGNED`| NO | None | Forecast target year (e.g., $2018$) |
| `predicted_consumption_kwh` | `DECIMAL(14,3)` | NO | None | Estimated monthly electricity consumption ($\text{kWh}$) |
| `model_name` | `VARCHAR(100)` | NO | `'LinearRegression'`| Originating algorithm (e.g. `RidgeRegression_v2`) |
| `model_version` | `VARCHAR(50)` | YES | `'1.0'` | Model artifact release version |
| `notes` | `TEXT` | YES | `NULL` | Prediction context, bounds, or feature lineage metadata |
| `created_at` | `TIMESTAMP` | NO | `CURRENT_TIMESTAMP` | Inference execution timestamp |

**Indexes & Constraints:**
* `PRIMARY KEY (`id`)`
* `UNIQUE KEY unique_pred_building_meter_year_month (`building_id`, `meter_id`, `prediction_year`, `prediction_month`)`
* `INDEX idx_pred_building_meter (`building_id`, `meter_id`)`
* `INDEX idx_pred_year_month (`prediction_year`, `prediction_month`)`
* `INDEX idx_pred_date (`prediction_date`)`

---

### 3.4 Table: `reports`
Stores analytical report snapshots, summaries, and executive briefing audits.

| Column | Data Type | Nullable | Default | Constraints & Description |
| :--- | :--- | :---: | :---: | :--- |
| `id` | `INT` | NO | *Auto* | Primary Key |
| `building_id` | `VARCHAR(100)` | NO | None | Associated facility identifier |
| `report_title` | `VARCHAR(150)` | NO | None | Human-readable report title |
| `report_type` | `VARCHAR(50)` | NO | `'monthly_summary'`| Category (`monthly_summary`, `prediction_audit`) |
| `start_date` | `DATE` | NO | None | Window start date |
| `end_date` | `DATE` | NO | None | Window end date |
| `summary_text` | `TEXT` | YES | `NULL` | Formatted markdown or text summary narrative |
| `created_by` | `INT` | YES | `NULL` | Foreign Key referencing `users(id)` |
| `created_at` | `TIMESTAMP` | NO | `CURRENT_TIMESTAMP` | Report generation timestamp |

**Indexes & Constraints:**
* `PRIMARY KEY (`id`)`
* `CONSTRAINT fk_reports_user FOREIGN KEY (`created_by`) REFERENCES users(`id`) ON DELETE SET NULL`
* `INDEX idx_reports_building (`building_id`)`
* `INDEX idx_reports_created_by (`created_by`)`

---

## 4. Idempotent Upsert Design & Atomic Operations

A core reliability requirement of EnerVision is **idempotent prediction persistence**. When a facility manager requests a 12-month prediction for 2018 multiple times, the system must update the forecast rather than creating duplicate rows or crashing with SQL integrity errors.

This is executed via native MySQL prepared statements utilizing `ON DUPLICATE KEY UPDATE`:

```sql
INSERT INTO predictions (
    building_id,
    meter_id,
    prediction_date,
    prediction_month,
    prediction_year,
    predicted_consumption_kwh,
    model_name,
    model_version,
    notes
) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
ON DUPLICATE KEY UPDATE
    predicted_consumption_kwh = VALUES(predicted_consumption_kwh),
    model_name = VALUES(model_name),
    model_version = VALUES(model_version),
    notes = VALUES(notes),
    created_at = CURRENT_TIMESTAMP;
```

Because `(building_id, meter_id, prediction_year, prediction_month)` is governed by `UNIQUE KEY unique_pred_building_meter_year_month`, this query executes in $O(1)$ index lookup time, ensuring zero duplicate records and maintaining continuous referential integrity.

---

## 5. Schema Deployment & Seeding Order

To reproduce the exact production database:

1. **Schema Initialization (`database/schema.sql`):**
   Drops child tables (`reports`, `predictions`) prior to parent tables (`users`, `energy_data`) and recreates all tables with indexes and constraints.
2. **User Seeding (`database/seed.sql`):**
   Seeds initial administrative and staff accounts with pre-computed BCrypt hashes:
   - Admin: `admin@enervision.local` (`AdminPassword123!`)
   - Analyst: `analyst@enervision.local` (`UserPassword123!`)
3. **Historical Data Seeding (`database/seeds/seed_data.sql`):**
   Loads 24 monthly records ($11,475,365.26\text{ kWh}$) from the cleaned BDG2 dataset for building `Hog_office_Betsy`.
