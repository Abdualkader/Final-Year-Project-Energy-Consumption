# EnerVision — Smart Web-Based Energy Consumption Prediction System

EnerVision is an academic final-year software engineering project designed to manage historical commercial building energy consumption data and predict future monthly electricity consumption using machine learning techniques.

---

## Final Graduation Documentation Suite

The complete engineering and scientific documentation suite is available in [`docs/`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs):

| Document | Description |
| :--- | :--- |
| **[Project Overview](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs/project_overview.md)** | Academic problem statement, objectives, KPIs, and scope boundaries. |
| **[System Architecture](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs/system_architecture.md)** | Three-Layer Monolith design, component responsibilities, and STDIN/STDOUT IPC bridge. |
| **[Database Design](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs/database_design.md)** | MySQL InnoDB relational schema, ERD, 3NF data dictionary, indexes, and idempotent upserts. |
| **[Dataset & Preprocessing](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs/dataset_and_preprocessing.md)** | BDG2 data curation, 17,544 continuous hours, monthly rollup, and cyclical harmonics. |
| **[Machine Learning Methodology](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs/machine_learning_methodology.md)** | Evaluated estimators, Harmonic Seasonal Linear Regression formulation, and recursive forecasting. |
| **[Model Evaluation & Benchmarking](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs/model_evaluation.md)** | Holdout vs walk-forward benchmarks ($R^2=0.9304$, $\text{MAPE}=12.02\%$), residuals, and candidate justification. |
| **[Installation & Setup Guide](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs/installation_and_setup.md)** | Automated one-click scripts, manual XAMPP/Python setup, configuration, and troubleshooting. |
| **[User Operational Guide](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs/user_guide.md)** | End-user manual for facility managers: login, dashboard, filtering, predictions, and reports. |
| **[Testing & QA Summary](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs/testing_summary.md)** | Verification summary of 276 automated test assertions (100% pass rate) and defect resolutions. |
| **[Known Limitations & Roadmap](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs/known_limitations.md)** | Academic scope discipline, single-building boundary, stationary climate assumption, and future roadmap. |
| **[Graduation Demonstration Guide](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs/graduation_demonstration_guide.md)** | Step-by-step 8-stage defense presentation script, committee Q&A defense, and contingency plan. |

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

## Quick Start — One-Command Setup & Run (New Device Transfer)

To run EnerVision on any new computer with automatic requirement checks, dependency downloads, database initialization, and application launch:

### Option A: Double-Click Batch File (Windows)
Double-click [`run.bat`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/run.bat) in the project root directory.

### Option B: PowerShell Command
```powershell
powershell -ExecutionPolicy Bypass -File .\setup_and_run.ps1
```

### Option C: Python Command (Cross-Platform)
```bash
python run.py
```

### Option D: macOS Quick Launcher (Apple Silicon & Intel)
Open Terminal in the project root directory and execute:
```bash
chmod +x run_mac.sh setup_and_run_mac.sh
./run_mac.sh
```
*(Alternatively, execute directly: `./setup_and_run_mac.sh` or `./run.sh`)*

The script will automatically:
1. Verify macOS environment, architecture (Apple Silicon / Intel), and Homebrew.
2. Verify Python 3.10+, create an isolated `.venv` (preventing macOS PEP 668 conflicts), and install dependencies from `requirements.txt`.
3. Verify PHP 8.2+ and required MySQL PDO extensions (offering automated Homebrew installation if missing).
4. Verify MySQL server on port 3306 and automatically start the daemon (Homebrew service, `mysql.server`, or XAMPP/MAMP).
5. Create `.env`, initialize database schema, and seed the authentic 24 months of BDG2 energy records.
6. Launch the local web server and open the web browser to `http://127.0.0.1:8000`.

---

## Manual Development Setup (Step-by-Step)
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
│   ├── project_overview.md   # Academic problem statement, objectives, KPIs, and scope
│   ├── system_architecture.md# Monolithic 3-layer architecture & subprocess IPC bridge
│   ├── database_design.md    # MySQL InnoDB relational schema, ERD, 3NF dictionary
│   ├── dataset_and_preprocessing.md # BDG2 extraction, 17,544h rollup & harmonics
│   ├── machine_learning_methodology.md # Evaluated models, formulas & recursive inference
│   ├── model_evaluation.md   # Holdout benchmarks (R²=0.9304, MAPE=12.02%) & residuals
│   ├── installation_and_setup.md # Automated & manual setup, configuration & health checks
│   ├── user_guide.md         # End-user operational manual for facility analysts
│   ├── testing_summary.md    # 276 automated test assertions (100% pass) & QA verification
│   ├── known_limitations.md  # Boundaries, stationary climate assumption & future roadmap
│   ├── graduation_demonstration_guide.md # 8-step defense script, Q&A defense & contingency
│   ├── week-01/ to week-13/  # Weekly milestone progress and sprint documentation
├── frontend/                 # Presentation Layer (HTML5, Bootstrap 5, Vanilla JS, Chart.js)
├── ml/                       # Machine Learning Pipeline & Artifacts
│   ├── data/                 # Standardized dataset loader & validation guards
│   ├── preprocessing/        # Feature engineering pipeline & cyclical harmonics
│   ├── training/             # Baseline estimators, Linear Regression & Candidate serialization
│   ├── models/               # Serialized model artifacts (.joblib) & metadata (.json)
│   ├── prediction/           # Standalone inference engine (EnergyPredictor)
│   ├── evaluation/           # Multi-model comparison engine, reports & high-res figures
│   └── tests/                # Automated pytest suite for ML components (25 tests)
├── tests/                    # Project regression test suites (Pytest + PHP PDO - 276 tests)
│   ├── test_week_13_qa.py    # Week 13 Comprehensive QA & Release Candidate Suite (20 tests)
│   ├── test_full_system_integration.py # Full 4-layer end-to-end integration suite (20 tests)
│   ├── test_prediction_integration.php # PHP bridge, IPC & idempotent upsert harness (43 tests)
│   ├── test_prediction_api.py # Pytest HTTP Prediction API integration suite (5 tests)
│   ├── test_preprocessing.py # Preprocessing validation tests (8 tests)
│   ├── test_monthly_aggregation.py # Monthly aggregation & feature tests (7 tests)
│   ├── test_database.py      # Pytest MySQL schema & data validation (8 tests)
│   ├── test_database.php     # PHP PDO database connection & constraint tests (11 tests)
│   ├── test_backend.php      # PHP Backend Services & CRUD test harness (41 tests)
│   ├── test_backend_api.py   # Pytest HTTP API Endpoint integration suite (10 tests)
│   ├── test_csv_import.php   # PHP CSV ingestion & transaction safety tests (30 tests)
│   ├── test_frontend.py      # Static frontend asset & UI contract tests (8 tests)
│   ├── test_week_07_energy_management.py # Week 7 integration tests (7 tests)
│   └── test_week_08_dashboard.py # Week 8 dashboard analytics tests (8 tests)
├── AGENTS.md                 # Agent development guidelines & constraints
├── PROJECT_REFERENCE.md      # Master 14-week specification & reference manual
├── pytest.ini                # Pytest configuration & pythonpath settings
└── README.md                 # Project setup and documentation guide
```

---

## Running Verification Tests (276 Automated Tests Passing — 100% Pass Rate)

EnerVision includes 276 comprehensive automated tests across all 4 layers of the monolith:

### 1. Week 13 QA & Release Candidate Test Suite (20 tests)
Verify end-to-end security, command injection immunity, SQL injection defense, session lifecycles, and performance:
```powershell
pytest tests/test_week_13_qa.py -v
```

### 2. Full-Stack End-to-End System Integration Suite (20 tests)
Verify the complete request lifecycle across browser assets, PHP session auth, Python subprocess bridge, and MySQL database:
```powershell
pytest tests/test_full_system_integration.py -v
```

### 3. PHP Prediction Service & Bridge Harness (43 assertions)
Verify PHP `proc_open` IPC communication, JSON payload streaming, and atomic database upserts:
```powershell
& "C:\xampp\php\php.exe" tests/test_prediction_integration.php
```

### 4. Full Python Test Suite (151 tests covering ML, API, DB, and Preprocessing)
```powershell
pytest -v
```

### 5. PHP Backend Services & CRUD Test Harness (41 assertions)
```powershell
& "C:\xampp\php\php.exe" tests/test_backend.php
```

### 6. PHP CSV Ingestion & Rollback Safety Harness (30 assertions)
```powershell
& "C:\xampp\php\php.exe" tests/test_csv_import.php
```

### 7. Database Connection & DDL Constraints Harness (11 assertions)
```powershell
& "C:\xampp\php\php.exe" tests/test_database.php
```

### 5. PHP CSV Ingestion & Rollback Safety Harness (30 assertions)
```powershell
& "C:\xampp\php\php.exe" tests/test_csv_import.php
```

### 6. Database Connection & DDL Constraints Harness (11 assertions)
```powershell
& "C:\xampp\php\php.exe" tests/test_database.php
```

---

## Machine Learning Pipeline Execution

Run Week 10 Multi-Model Comparison & Residual Diagnostics:
```powershell
python -m ml.evaluation.comparison
```

Train and serialize Candidate Model v2 and alternative estimators:
```powershell
python -m ml.training.train_candidate
```

Generate Week 10 publication-quality evaluation figures:
```powershell
python -m ml.evaluation.visualize_week10
```

Generate baseline evaluation figures:
```powershell
python -m ml.evaluation.visualize
```

Generate predictions using the inference engine:
```powershell
# Predict single month (e.g. July 2018)
python -m ml.prediction.predict --year 2018 --month 7

# Forecast 12 months ahead
python -m ml.prediction.predict --year 2018 --month 1 --periods 12
```

---

## Selected Building Profile

* **Dataset Source:** Building Data Genome Project 2 (BDG2)
* **Building Identifier:** `Hog_office_Betsy`
* **Primary Use:** Office facility ($23,175\text{ m}^2$)
* **Time Range:** January 1, 2016 – December 31, 2017 (24 continuous months, 17,544 valid hours)
* **Total 2-Year Electricity:** $11,475,365.26\text{ kWh}$
