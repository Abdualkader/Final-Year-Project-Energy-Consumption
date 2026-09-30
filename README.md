# EnerVision — Smart Web-Based Energy Consumption Prediction System

EnerVision is an academic final-year software engineering project designed to manage historical commercial building energy consumption data and predict future monthly electricity consumption using machine learning techniques.

---

## Architecture Overview

EnerVision is built as a **Clean Three-Layer Monolith**:
1. **Presentation Layer:** Bootstrap 5, Vanilla CSS, Responsive UI, and JavaScript (ES6+).
2. **Application / Business Layer:** Native PHP (Clean MVC with PDO prepared statements).
3. **Database Layer:** MySQL / MariaDB (InnoDB storage engine, UTF-8 MB4 encoding).
4. **Machine Learning Module:** Python 3 (Pandas, NumPy, Scikit-learn, Matplotlib).

---

## System Requirements

* **Web Server & Database:** XAMPP for Windows (Apache 2.4+, MySQL 8.0+ / MariaDB 10.4+, PHP 8.2+)
* **PHP Extensions:** `pdo`, `pdo_mysql`, `mysqli` (enabled by default in XAMPP)
* **Python Environment:** Python 3.10+ (tested on Python 3.13)
  * Packages: `pandas`, `numpy`, `scikit-learn`, `matplotlib`, `pymysql`, `pytest`

---

## Local Development Setup

### 1. Start XAMPP Services
Ensure that Apache and MySQL are running in XAMPP Control Panel or via PowerShell:
```powershell
# Start MySQL Daemon
& "C:\xampp\mysql\bin\mysqld.exe" --defaults-file="C:\xampp\mysql\bin\my.ini" --console

# Start Apache HTTP Server
& "C:\xampp\apache\bin\httpd.exe"
```

### 2. Python Environment Setup
Install required Python dependencies:
```powershell
pip install pandas numpy scikit-learn matplotlib pymysql pytest
```

### 3. Initialize MySQL Database
Create the `enervision` database and required tables using the reproducible schema script:
```powershell
Get-Content database/schema.sql | & "C:\xampp\mysql\bin\mysql.exe" -u root
```

### 4. Seed Database with Authentic Week 3 Energy Data
Import default user accounts and the authentic 24-month processed dataset (`Hog_office_Betsy`):
```powershell
& "C:\xampp\php\php.exe" database/seeds/seed_database.php
```

Alternatively, you can import the standalone SQL dump:
```powershell
Get-Content database/seeds/seed_data.sql | & "C:\xampp\mysql\bin\mysql.exe" -u root enervision
```

### Default Credentials (Local Development)
* **Administrator:** `admin@enervision.local` / `AdminPassword123!`
* **Energy Analyst:** `analyst@enervision.local` / `UserPassword123!`

---

## Project Structure

```
Final Year Project/
├── backend/
│   ├── config/               # App configuration & PDO connection manager
│   ├── models/               # Domain models (User, EnergyData, Prediction)
│   ├── services/             # Business services (UserService, EnergyDataService, PredictionService)
│   ├── middleware/           # Auth and role verification middleware
│   ├── utils/                # Validation engine & Response formatter
│   └── api/                  # REST-style JSON endpoints (energy, users, predictions)
├── data/
│   ├── raw/                  # Raw BDG2 dataset files (electricity.csv, metadata.csv)
│   ├── processed/            # Cleaned hourly & aggregated monthly CSV datasets
│   └── exploration/          # EDA distribution and time-series visualization charts
├── database/
│   ├── schema.sql            # Master DDL database schema
│   └── seeds/
│       ├── seed_database.php # PHP PDO database seeder & CSV importer
│       └── seed_data.sql     # Standalone SQL data dump
├── docs/
│   ├── week-01/              # Week 1: Dataset exploration & candidate selection
│   ├── week-02/              # Week 2: Cleaning & preprocessing reports
│   ├── week-03/              # Week 3: Monthly aggregation & EDA reports
│   ├── week-04/              # Week 4: Database implementation & environment setup
│   └── week-05/              # Week 5: Backend foundation & API documentation
├── ml/
│   └── preprocessing/        # Data cleaning and aggregation pipelines (Python)
├── tests/                    # Automated test suites (Pytest + PHP PDO)
│   ├── test_preprocessing.py # Preprocessing validation tests (8 tests)
│   ├── test_monthly_aggregation.py # Monthly aggregation & feature tests (7 tests)
│   ├── test_database.py      # Pytest MySQL schema & data validation (8 tests)
│   ├── test_database.php     # PHP PDO database connection & constraint tests (11 tests)
│   ├── test_backend.php      # PHP Backend Services & CRUD test harness (33 tests)
│   └── test_backend_api.py   # Pytest HTTP API Endpoint integration suite (10 tests)
├── AGENTS.md                 # Agent development guidelines & constraints
├── PROJECT_REFERENCE.md      # Master 14-week specification & reference manual
└── README.md                 # Project setup and documentation guide
```

---

## Running Verification Tests

Run the full Python test suite (33 tests covering preprocessing, monthly aggregation, database, and HTTP API):
```powershell
python -m pytest tests/ -v
```

Run the PHP backend services and CRUD verification harness (33 assertions):
```powershell
& "C:\xampp\php\php.exe" tests/test_backend.php
```

Run the PHP PDO database schema test suite (11 assertions):
```powershell
& "C:\xampp\php\php.exe" tests/test_database.php
```

---

## Selected Building Profile

* **Dataset Source:** Building Data Genome Project 2 (BDG2)
* **Building Identifier:** `Hog_office_Betsy`
* **Primary Use:** Office facility ($23,175\text{ m}^2$)
* **Time Range:** January 1, 2016 – December 31, 2017 (24 continuous months, 17,544 valid hours)
* **Total 2-Year Electricity:** $11,475,365.26\text{ kWh}$
