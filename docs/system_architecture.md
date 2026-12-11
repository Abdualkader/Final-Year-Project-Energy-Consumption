# EnerVision — System Architecture & Component Design

> **Document:** `docs/system_architecture.md`  
> **System Name:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Pattern:** Clean Three-Layer Monolith with Sandboxed Subprocess ML Bridge  
> **Milestone:** Final Graduation Release (Week 14)  

---

## 1. Architectural Philosophy & Overview

EnerVision is engineered as a **Clean Three-Layer Monolith**. In contrast to distributed microservice architectures that introduce excessive network latency, container orchestration overhead, and high deployment complexity, EnerVision prioritizes maintainability, deterministic testability, data integrity, and low-latency execution on a single workstation or server.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       PRESENTATION LAYER (Frontend)                         │
│   • UI Framework: HTML5, CSS3 Custom Tokens (app.css), Bootstrap 5.3.3      │
│   • Visualization Engine: Chart.js 4.4 Dual-Series Time-Series Canvases     │
│   • Client Controllers: app.js, api.js, predictions.js, dashboard.js        │
│   • Dynamic Session Reflection: User avatar, role badges, interactive modals│
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │ HTTP / REST-Style JSON
                                       │ Fetch API with Credentials
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    APPLICATION & SERVICE LAYER (PHP 8.2)                    │
│   • REST Controllers: /backend/api/{auth, energy, predictions, dashboard}   │
│   • Security Guard: AuthMiddleware (BCrypt Session Auth, SameSite=Lax)      │
│   • Business Services:                                                      │
│       - EnergyDataService: Monthly queries, statistics, CRUD operations     │
│       - PredictionService: Persistence, historical comparisons, upserts     │
│       - UserService: User retrieval, verification, password hashing         │
│       - CsvImportService: Ingestion, MIME checks, transactional rollback    │
│       - PythonPredictionBridge: Subprocess runner (proc_open + STDIN)       │
│   • Core Utilities: Response (Sanitized JSON), Validation (Typed rules)     │
└───────────────────────┬─────────────────────────────┬───────────────────────┘
                        │ SQL Prepared Statements      │ Bidirectional IPC Pipe
                        │ PDO (utf8mb4, Exceptions)   │ JSON STDIN / STDOUT
                        ▼                             ▼
┌────────────────────────────────┐  ┌─────────────────────────────────────────┐
│     DATABASE LAYER (MySQL)     │  │       SCIENTIFIC ML MODULE (Python)     │
│  • Storage Engine: InnoDB      │  │  • Python Runtime: Python 3.10–3.13     │
│  • enervision Schema:          │  │  • Packages: scikit-learn, pandas, numpy│
│      - users (BCrypt Auth)     │  │  • Inference CLI: ml.prediction.predict │
│      - energy_data (24 Mo BDG2)│  │  • Model: candidate_model_v2.joblib     │
│      - predictions (Upsert)    │  │  • Pipeline: candidate_pipeline_v2.joblib│
│      - reports (Audit & FK)    │  │  • Metadata: candidate_metadata_v2.json │
└────────────────────────────────┘  └─────────────────────────────────────────┘
```

---

## 2. Layer Responsibilities & Component Inventory

### 2.1 Presentation Layer (Frontend)
* **Location:** `frontend/`
* **Technologies:** HTML5, CSS3, JavaScript (ES6+), Bootstrap 5.3.3, Chart.js 4.4, Bootstrap Icons 1.11.3.
* **Component Responsibilities:**
  - `pages/dashboard.html` / `js/dashboard.js`: Renders historical energy KPIs, multi-metric time-series bar/line charts, and year/date-range filtering controls.
  - `pages/predictions.html` / `js/predictions.js`: Manages prediction horizon submission (1–12 months), displays live active forecast KPI cards, renders dual-series Chart.js timelines (solid historical vs. dashed ML prediction), and provides an interactive history table with a variance inspection modal.
  - `pages/energy-data.html` / `js/energy-data.js`: Provides tabular inspection of the 24 monthly records, manual record addition/editing modals, and drag-and-drop CSV ingestion with progress feedback.
  - `pages/login.html`: Secure authentication interface with input validation and loading spinners.
  - `js/api.js`: Unified API client managing HTTP requests, JSON parsing, active request tracking, and standardized error dispatching.
  - `js/app.js`: Global layout manager handling responsive sidebar toggling, backend online/offline indicators, settings preferences, and dynamic session identity reflection.

### 2.2 Application & Business Service Layer (PHP Backend)
* **Location:** `backend/`
* **Technologies:** Native PHP 8.2 (Clean MVC without third-party frameworks).
* **Component Responsibilities:**
  - `services/EnergyDataService.php`: Encapsulates historical reading retrieval, summary metrics calculation, date filtering, and CRUD operations with prepared statements.
  - `services/PredictionService.php`: Manages prediction generation orchestration, historical variance calculations, history pagination, and idempotent database upsert.
  - `services/PythonPredictionBridge.php`: Spawns a sandboxed `proc_open` process executing Python inference, streaming inputs over STDIN and capturing output via STDOUT.
  - `services/CsvImportService.php`: Handles multi-layer CSV validation (MIME, extension, headers, row rules, duplicates) and transactional rollback (`all_or_nothing`).
  - `middleware/AuthMiddleware.php`: Handles server-side session authentication, role enforcement (`Admin`, `Analyst`), and secure cookie issuance.
  - `utils/Response.php`: Formats standardized JSON response envelopes (`success`, `message`, `data`, `errors`) and sanitizes 500-level error messages to prevent information leakage.
  - `utils/Validation.php`: Validates data types, integer ranges, date formats, email addresses, and energy boundaries.

### 2.3 Database Layer (MySQL)
* **Location:** `database/`
* **Technologies:** MySQL 8.0 / MariaDB 10.4+, InnoDB storage engine, `utf8mb4_unicode_ci` collation.
* **Schema Responsibilities:**
  - `energy_data`: Stores 24 months of authentic BDG2 electricity meter observations ($11,475,365.26\text{ kWh}$) with unique constraint `unique_building_meter_year_month`.
  - `predictions`: Stores generated ML forecasts with composite unique key `unique_pred_building_meter_year_month (building_id, meter_id, prediction_year, prediction_month)`.
  - `users`: Stores user accounts with BCrypt password hashes and role enumerations (`admin`, `user`).
  - `reports`: Stores comparative audit snapshots with foreign key enforcement on `created_by` referencing `users(id)`.

### 2.4 Scientific Machine Learning Module (Python)
* **Location:** `ml/`
* **Technologies:** Python 3.10–3.13, Scikit-learn, Pandas, NumPy, Joblib.
* **Module Responsibilities:**
  - `preprocessing/features.py`: Computes cyclical trigonometric harmonics ($\sin(2\pi \cdot m / 12)$, $\cos(2\pi \cdot m / 12)$), calendar attributes, and historical lag regressors.
  - `models/candidate_model_v2.joblib`: Serialized Ridge Regularized Linear Regression model ($R^2 = 0.8807$).
  - `prediction/predict.py`: Standalone CLI and JSON streaming engine executing iterative closed-form multi-month predictions.

---

## 3. Inter-Process Communication (IPC) Architecture

The bridge between PHP and Python uses **bidirectional streaming over standard I/O (STDIN/STDOUT)**:

```
[PHP Application Layer]
       │
       ▼ (1) Encode Request Array to JSON
  json_encode(['building_id' => '...', 'year' => 2018, 'month' => 1, 'periods' => 6])
       │
       ▼ (2) proc_open("python -m ml.prediction.predict", descriptors, pipes)
  Piped directly to Process STDIN Descriptor [0]
       │
       ▼
[Python Subprocess: predict.py]
       │
       ├─► (3) Read raw string from sys.stdin & parse JSON
       ├─► (4) EnergyPredictor loads candidate_pipeline_v2.joblib
       ├─► (5) Construct cyclical features & lag regressors
       ├─► (6) Scikit-learn Ridge estimator computes continuous kWh point forecasts
       └─► (7) Serialize output to JSON and flush to sys.stdout
       │
       ▼
[PHP Application Layer]
       │
       ├─► (8) Read STDOUT Descriptor [1] & proc_close()
       ├─► (9) Decode JSON into structured PHP array
       ├─► (10) Execute PredictionService::saveOrUpdatePrediction() (MySQL Upsert)
       └─► (11) Return standardized HTTP JSON response to Frontend
```

### Security Benefits of STDIN Streaming:
1. **Shell Injection Immunity:** User parameters are never concatenated into shell command strings.
2. **No Command-Line Length Limits:** Eliminates Windows `cmd.exe` 8,191-character command length restrictions.
3. **Internal Path Concealment:** Non-zero exit codes or exceptions in Python are trapped in PHP, logged to server error logs, and masked with a generic user message.

