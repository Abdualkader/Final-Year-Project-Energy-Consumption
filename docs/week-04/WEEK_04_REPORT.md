# EnerVision — Week 4 Summary Report
## Development Environment and MySQL Database Implementation

> **Project:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Milestone:** Week 4 of 14  
> **Date:** October 2026  
> **Status:** Completed & Empirically Verified  

---

## 1. Overview & Objective

The objective of **Week 4** was to:
1. Configure, inspect, and verify the local development environment (PHP, Apache, MySQL, and Python).
2. Provision the system's MySQL database (`enervision`) with reproducible DDL scripts using the InnoDB engine and UTF-8 MB4 character set.
3. Create the initial database schema:
   * `users`: Authentication, access tiers (`admin`, `user`), and BCrypt password security.
   * `energy_data`: Storage for monthly electricity consumption observations adapted directly from the Week 3 dataset.
   * `predictions`: Schema for future ML model prediction results.
   * `reports`: Metadata and summaries for generated energy reports, linked to users via foreign keys.
4. Establish primary keys, unique constraints, foreign keys, and performance indexes.
5. Create a reproducible database seeder script (`database/seeds/seed_database.php`) to import the authentic 24-month processed dataset (`data/processed/monthly_energy_consumption.csv`) with zero data fabrication.
6. Verify the database through automated test suites in both PHP PDO (`tests/test_database.php`) and Python Pytest (`tests/test_database.py`).
7. Update documentation and setup instructions.

---

## 2. Environment Status

| Component | Target Requirement | Detected Version | Executable / Service Path | Status |
| :--- | :--- | :--- | :--- | :--- |
| **PHP** | PHP 8.1+ with PDO & MySQL | **PHP 8.2.12** | `C:\xampp\php\php.exe` | Verified (PDO, pdo_mysql, mysqli active) |
| **Apache** | HTTP Web Server | **Apache/2.4.58 (Win64)** | `C:\xampp\apache\bin\httpd.exe` | Active & serving HTTP on port 80 |
| **MySQL** | Relational Database | **MariaDB 10.4.32 (InnoDB)**| `C:\xampp\mysql\bin\mysqld.exe` | Active on port 3306 |
| **Python** | Python 3.10+ ML Environment | **Python 3.13.12** | `...\Python313\python.exe` | Verified (`pandas`, `numpy`, `scikit-learn`, `matplotlib`, `pymysql`, `pytest`) |

---

## 3. Database & Tables Created

* **Database Name:** `enervision`
* **Default Charset / Collation:** `utf8mb4` / `utf8mb4_unicode_ci`
* **Storage Engine:** `InnoDB`

### Tables Summary

1. **`users` (7 columns):**
   * Columns: `id` (PK), `name`, `email` (UK), `password` (BCrypt hash), `role` (ENUM), `created_at`, `updated_at`.
   * Seeded accounts: `admin@enervision.local` (admin) and `analyst@enervision.local` (user).
2. **`energy_data` (14 columns):**
   * Columns: `id` (PK), `building_id`, `meter_id`, `record_date`, `month`, `year`, `consumption_kwh`, `mean_hourly_kwh`, `peak_demand_kwh`, `min_hourly_kwh`, `std_hourly_kwh`, `hours_count`, `time_index`, `created_at`.
   * Constraints: `UNIQUE KEY uq_building_meter_year_month (building_id, meter_id, year, month)`.
   * Indexes: `KEY idx_building_meter_date`, `KEY idx_year_month`.
3. **`predictions` (11 columns):**
   * Columns: `id` (PK), `building_id`, `meter_id`, `prediction_date`, `prediction_month`, `prediction_year`, `predicted_consumption_kwh`, `model_name`, `model_version`, `notes`, `created_at`.
   * Indexes: `KEY idx_predictions_building_date`.
4. **`reports` (9 columns):**
   * Columns: `id` (PK), `building_id`, `report_title`, `report_type`, `start_date`, `end_date`, `summary_text`, `created_by` (FK -> `users.id`), `created_at`.
   * Foreign Key: `fk_reports_created_by` ON DELETE SET NULL ON UPDATE CASCADE.

---

## 4. Dataset Import & Integrity

* **Source File:** `data/processed/monthly_energy_consumption.csv` (Week 3 output).
* **Target Building:** `Hog_office_Betsy` (Primary electricity meter).
* **Records Imported:** **24 monthly records** (12 in 2016, 12 in 2017).
* **Total 2-Year Energy Consumed:** $\mathbf{11,475,365.26\text{ kWh}}$ (Exact match with BDG2).
* **Monthly Energy Range:** $202,201.65\text{ kWh}$ (Min, Nov 2017) to $1,002,230.32\text{ kWh}$ (Max, Aug 2016).
* **Average Monthly Energy:** $478,140.22\text{ kWh}$.
* **Data Provenance:** Strict authentic values from BDG2 — zero data fabrication.

---

## 5. Automated Verification Results

### Suite A: PHP PDO Verification (`tests/test_database.php`)
* Executed via: `& "C:\xampp\php\php.exe" tests/test_database.php`
* Total Tests: **11**
* Passed: **11 (100%)**
* Highlights:
  - Confirmed PDO connection, UTF-8 MB4 charset, exception error mode.
  - Validated BCrypt password hashing and `password_verify()` match.
  - Verified exact 24 monthly records and $11.48\text{ GWh}$ sum.
  - Verified UNIQUE constraint blocks duplicate month/year inserts.
  - Verified Foreign Key rejects orphan `created_by` records.

### Suite B: Python Pytest Suite (`tests/test_database.py`)
* Executed via: `python -m pytest tests/test_database.py -v`
* Total Tests: **8**
* Passed: **8 (100%)**
* Cumulative Project Test Suite: **23/23 tests passed** across all weeks.

---

## 6. Deliverables & Files Created

* [`database/schema.sql`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/database/schema.sql) — Reproducible MySQL DDL schema.
* [`database/seeds/seed_database.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/database/seeds/seed_database.php) — Database seeding script importing Week 3 CSV into MySQL.
* [`database/seeds/seed_data.sql`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/database/seeds/seed_data.sql) — Standalone SQL seed dump for instant restoration.
* [`tests/test_database.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/tests/test_database.php) — PHP PDO test script.
* [`tests/test_database.py`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/tests/test_database.py) — Pytest MySQL validation suite.
* [`docs/week-04/database_implementation.md`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs/week-04/database_implementation.md) — Comprehensive database design and dictionary document.
* [`docs/week-04/WEEK_04_REPORT.md`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs/week-04/WEEK_04_REPORT.md) — This milestone summary report.

---

## 7. Next Week (Week 5 Preview)

* **Scope:** Backend architecture setup & Historical Data CRUD module (PHP PDO).
* **Boundaries:** Implement MVC controller/model layer to query, display, filter, and manage monthly energy records in the web interface; prepare CSV upload handling.
