# MASTER REFERENCE — EnerVision
## Smart Web-Based Energy Consumption Prediction System

> **Document Type:** Project Master Reference & Engineering Guidelines  
> **Target System:** EnerVision (University Graduation Project)  
> **Development Lifecycle:** 14-Week Incremental Development  
> **Status:** Active Reference / Single Source of Truth  

---

## 1. Executive Summary & Objective

**EnerVision** is a web-based energy consumption management and machine learning prediction platform developed as a university graduation project. The system enables users to manage historical electricity consumption data for **one selected non-residential building**, visualize trends, and generate future monthly electricity consumption forecasts using machine learning.

### Primary Capabilities
- **Energy Data Management:** Manual record entry (CRUD) and batch CSV file upload with validation.
- **Validation Engine:** Strict sanitization, duplicate checks, numeric boundaries, and date formatting.
- **Historical Visualization:** Interactive trend analysis, monthly aggregation charts, and data tables.
- **Machine Learning Forecasting:** Time-series forecasting of monthly electricity consumption (kWh).
- **Comparative Reporting:** Side-by-side historical vs. predicted consumption reports.
- **Secure Web Dashboard:** Role-aware authentication, session control, and intuitive interface.

---

## 2. Project Scope & Anti-Patterns (Boundaries)

The scope is calibrated strictly for an **academic graduation project**. Enterprise over-engineering is explicitly prohibited.

### ❌ Strict Prohibitions (Out of Scope)
- **No Microservices / Distributed Systems / Kubernetes:** Monolithic three-layer architecture only.
- **No Cloud-Only Infrastructure:** Must run locally on standard XAMPP/Apache/MySQL environments.
- **No Real-Time IoT Hardware / Sensor Streaming:** Operates on historical meter datasets.
- **No Complex Deep Learning Architectures:** Linear/classical models first (explainability & baseline rigor).
- **No Multi-Building Enterprise Management:** Scope is constrained to **ONE** non-residential building.
- **No Mobile Applications or Payment Gateways.**
- **No Fabricated / Synthetic Mock Data:** Never invent statistics, model metrics, or dataset rows.

### Core Processing Pipeline
$$\text{BDG2 Historical Meter Data} \longrightarrow \text{Data Preprocessing} \longrightarrow \text{Monthly Aggregation} \longrightarrow \text{ML Prediction} \longrightarrow \text{MySQL Storage} \longrightarrow \text{Web Dashboard}$$

---

## 3. Dataset Guidelines: Building Data Genome Project 2 (BDG2)

The system relies on the **Building Data Genome Project 2 (BDG2)** open dataset:
1. **Exploration & Selection:** Screen BDG2 for non-residential buildings with clean, continuous electricity meter recordings.
2. **Single Building & Single Meter:** Select exactly **one** representative building and its primary electricity meter.
3. **Data Extraction:** Extract historical readings without modifying original raw data.
4. **Data Cleansing:** Remove outliers, handle missing values, and verify timestamp integrity.
5. **Aggregation:** Aggregate hourly/sub-hourly readings into monthly cumulative consumption ($\text{kWh}$).
6. **Data Integrity Rule:** If raw dataset files are absent locally, explicitly request them or provide acquisition steps; never invent readings or building metadata.

### ML-Ready Data Schema

| Field | Type | Description | Example |
| :--- | :--- | :--- | :--- |
| `building_id` | String | BDG2 identifier for selected building | `Office_Abigail` |
| `meter_id` | String | Electricity meter identifier | `electricity` |
| `year` | Integer | Four-digit calendar year | `2016` |
| `month` | Integer / String | Calendar month number / name | `5` or `May` |
| `consumption_kwh` | Float / Double | Total aggregated electricity consumption | `45230.75` |
| `record_timestamp` | DateTime | Canonical timestamp of aggregation window | `2016-05-01 00:00:00` |

---

## 4. Technology Stack & Environment

| Layer | Technologies | Justification |
| :--- | :--- | :--- |
| **Frontend** | HTML5, CSS3, JavaScript (ES6+), Bootstrap 5 | Responsive, standards-compliant, lightweight, non-bloated UI |
| **Backend** | PHP (Native / Clean OOP / MVC pattern) | Accessible, stable, standard graduation project runtime |
| **Database** | MySQL (via PDO with Prepared Statements) | Relational integrity, XAMPP native integration |
| **Machine Learning** | Python 3.x, Pandas, NumPy, Scikit-learn, Matplotlib | Industry-standard scientific and ML libraries |
| **Local Runtime** | XAMPP (Apache + MySQL), Python venv, Git | Turnkey local development environment |

---

## 5. Architectural Design (Three-Layer Architecture)

```
┌────────────────────────────────────────────────────────┐
│                   PRESENTATION LAYER                   │
│   Bootstrap 5 Dashboard • Chart.js • Data Tables • UI  │
└───────────────────────────┬────────────────────────────┘
                            │ HTTP Requests / Form Data
                            ▼
┌────────────────────────────────────────────────────────┐
│                   APPLICATION LAYER                    │
│   PHP Backend (Controllers, Services, Auth, PDO)       │
│                           │                            │
│                           ▼ (Executes CLI / Subprocess)│
│   Python ML Module (Training, Inference, Metrics)      │
└───────────────────────────┬────────────────────────────┘
                            │ Prepared SQL Queries
                            ▼
┌────────────────────────────────────────────────────────┐
│                      DATA LAYER                        │
│            MySQL Database (InnoDB Tables)              │
│       users • energy_data • predictions • logs         │
└────────────────────────────────────────────────────────┘
```

### Prediction Execution Cycle
1. **User Action:** User initiates a prediction request from the web UI.
2. **PHP Controller:** Validates session and input parameters.
3. **Historical Query:** PHP retrieves historical monthly consumption records from MySQL.
4. **Python Subprocess Invocation:** PHP invokes the Python inference script passing parameters (or standard JSON interface).
5. **Preprocessing & Inference:** Python executes model inference using serialized trained models (`.pkl`/`.joblib`).
6. **Result Capture:** Python returns structured JSON containing predicted kWh, confidence/metrics, and metadata.
7. **Persistence:** PHP persists the prediction record into the MySQL `predictions` table.
8. **View Rendering:** Dashboard updates dynamically to present historical vs. predicted figures.

---

## 6. Target Directory Structure

```
EnerVision/
│
├── backend/
│   ├── api/             # API endpoints (AJAX/Fetch handlers)
│   ├── config/          # Database connection (PDO) & app constants
│   ├── controllers/     # Request handlers & routing logic
│   ├── models/          # Data access objects (User, EnergyData, Prediction)
│   ├── services/        # Business logic & Python bridge service
│   └── uploads/         # Temporary CSV uploads directory
│
├── frontend/
│   ├── assets/          # Static images, icons, vendor bundles
│   ├── css/             # Custom styling augmenting Bootstrap 5
│   ├── js/              # Client-side scripts & chart configurations
│   └── pages/           # View templates (Dashboard, Login, Data Entry, Reports)
│
├── ml/
│   ├── data/            # Preprocessed feature tables for training
│   ├── preprocessing/   # Data extraction and cleaning scripts
│   ├── training/        # Model training and hyperparameter scripts
│   ├── evaluation/      # Metric computation (MAE, RMSE, R²) & plots
│   ├── prediction/      # Standalone inference script called by backend
│   └── models/          # Serialized model artifacts (.pkl, .joblib)
│
├── database/
│   ├── schema/          # DDL migration scripts (create_tables.sql)
│   └── seeds/           # Initial seeds (admin user, baseline building data)
│
├── data/
│   ├── raw/             # Raw BDG2 dataset files (read-only)
│   └── processed/       # Cleaned & monthly aggregated CSV exports
│
├── docs/                # Academic reports, architecture diagrams, screenshots
├── tests/               # Backend and ML unit/verification scripts
├── PROJECT_REFERENCE.md # This master reference document
└── README.md            # Repository overview & setup instructions
```

---

## 7. Database Specification

### 1. `users` Table
```sql
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role ENUM('admin', 'user') DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

### 2. `energy_data` Table
```sql
CREATE TABLE energy_data (
    id INT AUTO_INCREMENT PRIMARY KEY,
    building_id VARCHAR(100) NOT NULL,
    meter_id VARCHAR(50) NOT NULL,
    record_date DATE NOT NULL,
    month TINYINT UNSIGNED NOT NULL,
    year SMALLINT UNSIGNED NOT NULL,
    consumption_kwh DECIMAL(12, 3) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_building_meter (building_id, meter_id),
    INDEX idx_date (record_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

### 3. `predictions` Table
```sql
CREATE TABLE predictions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    building_id VARCHAR(100) NOT NULL,
    meter_id VARCHAR(50) NOT NULL,
    prediction_month TINYINT UNSIGNED NOT NULL,
    prediction_year SMALLINT UNSIGNED NOT NULL,
    predicted_consumption_kwh DECIMAL(12, 3) NOT NULL,
    model_name VARCHAR(100) NOT NULL,
    notes TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

---

## 8. Machine Learning Strategy & Data Science Rules

1. **Model Selection:** Start with baseline, explainable algorithms:
   - Primary: **Linear Regression**
   - Secondary / Benchmark: Ridge, Lasso, or simple Decision Tree / Random Forest regressor for comparison if required in Week 10.
2. **Chronological Splitting:** Never shuffle time-series data. Training set must strictly precede testing set chronologically.
3. **Evaluation Metrics:**
   - **MAE:** Mean Absolute Error ($\text{kWh}$)
   - **MSE:** Mean Squared Error
   - **RMSE:** Root Mean Squared Error ($\text{kWh}$)
   - **$R^2$:** Coefficient of Determination
4. **Data Science Integrity:**
   - Never fabricate accuracy scores or predictions.
   - All evaluation figures must be calculated by running Scikit-learn evaluation on authentic test splits.
   - Raw data files in `data/raw/` must remain immutable.

---

## 9. Security & Code Quality Standards

- **Database Access:** Mandatory use of `PDO` with parameterized prepared queries. Zero raw SQL string concatenation.
- **Authentication:** Password storage using `password_hash()` with `PASSWORD_BCRYPT` or `PASSWORD_ARGON2ID`. Verification via `password_verify()`.
- **Session Management:** Secure cookie flags (`HttpOnly`, `SameSite`), session regeneration on privilege escalation, and timeout handling.
- **File Upload Security:** Validate MIME types, extension whitelisting (`.csv`), file size limits, and randomized/safe destination naming.
- **Input Sanitization:** Sanitize all `$_GET`, `$_POST`, and CSV records. Prevent XSS via `htmlspecialchars()`.

---

## 10. 14-Week Development Roadmap

| Week | Phase | Milestone Output |
| :---: | :--- | :--- |
| **Week 1** | **Dataset Exploration** | Selected building/meter from BDG2, exploratory analysis, dataset justification report. |
| **Week 2** | **Data Cleaning** | Cleaning pipeline script, missing value imputation, anomaly removal, validation report. |
| **Week 3** | **Monthly Aggregation** | Monthly aggregated dataset ($\text{kWh}$), preliminary trend charts & analysis. |
| **Week 4** | **Environment & DB** | XAMPP/MySQL environment configured, schema DDL scripts, verified connection. |
| **Week 5** | **Backend Foundations** | PHP PDO connection class, MVC skeleton, CRUD repository for energy records. |
| **Week 6** | **Frontend Skeleton** | Bootstrap 5 layout, navigation bar, landing page, and login view templates. |
| **Week 7** | **Data Management UI** | CSV upload handler, manual data entry modal/page, validation rules, DB persistence. |
| **Week 8** | **Historical Dashboard** | Data table with pagination/search, Chart.js time-series trend charts, summary metrics. |
| **Week 9** | **Initial ML Model** | Python training pipeline, train/test split, initial Linear Regression model artifact. |
| **Week 10** | **Model Evaluation** | Evaluation suite (MAE, RMSE, $R^2$), model comparison, serialized production model. |
| **Week 11** | **Python Predictor Module**| Reusable CLI/JSON inference service script taking parameters and returning predictions. |
| **Week 12** | **System Integration** | PHP backend integration with Python ML module, automated prediction persistence & UI display. |
| **Week 13** | **Verification & Testing** | Comprehensive end-to-end testing, error handling checks, edge-case remediation. |
| **Week 14** | **Deployment & Documentation**| Final system verification, academic report figures, presentation prep, and final README. |

---

## 11. Incremental Execution Protocol (Vibe-Coding Rules)

> [!IMPORTANT]
> **Weekly Boundary Rule:**
> When a weekly task is requested (e.g., Week 1), implement **ONLY** the scope designated for that specific week. Do NOT preemptively implement subsequent weeks.

### Protocol for Every Weekly Prompt
1. **Inspect First:** Check existing repository structure and previously delivered artifacts.
2. **Reuse & Maintain:** Build upon existing components without refactoring working modules unnecessarily.
3. **Confine Scope:** Strictly restrict changes to the active week's objectives.
4. **Test & Verify:** Run automated or manual verification for all created/modified files.
5. **Standardized Progress Report:** Every week's response must conclude with:
   - **Completed:** Summary of items implemented.
   - **Files Changed:** Catalog of created and updated files.
   - **Testing:** Verification methods executed and their empirical outcomes.
   - **Output:** Artifacts produced.
   - **Issues / Blockers:** Unresolved technical items (if any).
   - **Next Week:** Preview of upcoming week's focus.
