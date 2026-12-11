# EnerVision — Full Application System Integration (Week 12)

> **Document:** `docs/week-12/system_integration.md`  
> **System Name:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Target Building:** `Hog_office_Betsy` (Primary Electricity Meter)  
> **Architecture Pattern:** Clean Three-Layer Monolith with Sandboxed Subprocess ML Bridge  

---

## 1. Executive Summary & Objective

Week 12 represents the complete integration milestone of EnerVision. Rather than introducing experimental technologies or rebuilding existing components, Week 12 brings all previously engineered modules into a unified, hardened, end-to-end operational software product:

1. **Presentation Layer:** Responsive, accessible web interface built with Bootstrap 5, custom design system (`app.css`), ES6 JavaScript modular controllers (`app.js`, `api.js`, `predictions.js`, `dashboard.js`), and Chart.js 4.4 interactive visualizations.
2. **Application / Business Layer:** Native PHP MVC architecture with strict PDO prepared statements, domain services (`PredictionService`, `EnergyDataService`, `UserService`), secure session authentication middleware (`AuthMiddleware`), and a sandboxed process execution bridge (`PythonPredictionBridge`).
3. **Database Layer:** Relational MySQL (InnoDB) database enforcing primary and unique integrity constraints (`unique_pred_building_meter_year_month`), foreign keys with referential actions, and indexed queries.
4. **Machine Learning Module:** Scientific Python 3 module utilizing Scikit-learn, Pandas, and NumPy, packaging serialized candidate models (`candidate_model_v2.joblib`, `candidate_pipeline_v2.joblib`) and metadata for closed-form multi-horizon monthly forecasting.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       PRESENTATION LAYER (Frontend)                         │
│   • HTML5 / Bootstrap 5 / Vanilla CSS Design Tokens (Dark Navbar / Indigo)   │
│   • Modular ES6 Client SDK: api.js (AuthApi, PredictionApi, EnergyApi)     │
│   • Interactive UI Controllers: predictions.js, dashboard.js, app.js        │
│   • Chart.js Dual-Series Visualization (Historical Actuals vs ML Forecast)  │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │ HTTP / REST-Style JSON
                                       │ Fetch API with Credentials
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    APPLICATION & SERVICE LAYER (PHP 8.2)                    │
│   • REST Endpoints: /backend/api/{auth, energy, predictions}/*.php          │
│   • Session Guard & Role Auth: AuthMiddleware (Admin / Analyst)             │
│   • Domain Logic: UserService, EnergyDataService, PredictionService         │
│   • Secure Subprocess Bridge: PythonPredictionBridge (proc_open + STDIN)    │
└───────────────────────┬─────────────────────────────┬───────────────────────┘
                        │ SQL Prepared Statements      │ Bidirectional IPC
                        │ PDO (utf8mb4, Exceptions)   │ JSON STDIN / STDOUT
                        ▼                             ▼
┌────────────────────────────────┐  ┌─────────────────────────────────────────┐
│     DATABASE LAYER (MySQL)     │  │       SCIENTIFIC ML MODULE (Python)     │
│  • enervision Schema (InnoDB)  │  │  • Inference CLI: ml.prediction.predict │
│  • users (Bcrypt Passwords)    │  │  • Service: EnergyPredictor             │
│  • energy_data (24 Mo BDG2)    │  │  • Pipeline: candidate_pipeline_v2      │
│  • predictions (Unique Upsert) │  │  • Model: candidate_model_v2.joblib     │
└────────────────────────────────┘  └─────────────────────────────────────────┘
```

---

## 2. Multi-Layer Component Inventory & Directory Map

EnerVision's project structure adheres to clear layer boundaries, with zero extraneous framework bloat:

```
Final Year Project/
├── backend/
│   ├── config/
│   │   ├── app.php                   # Global paths, python executable, execution limits
│   │   └── database.php              # PDO Database singleton connection manager
│   ├── middleware/
│   │   └── AuthMiddleware.php        # Server-side session verification & role enforcement
│   ├── models/
│   │   ├── User.php                  # User domain entity
│   │   ├── EnergyData.php            # Energy consumption domain entity
│   │   └── Prediction.php            # Prediction result domain entity
│   ├── services/
│   │   ├── UserService.php           # User credentials, Bcrypt verification & management
│   │   ├── EnergyDataService.php     # Ingestion, validation, stats & aggregation logic
│   │   ├── PredictionService.php     # Prediction persistence, idempotent upsert & history
│   │   └── PythonPredictionBridge.php# proc_open STDIN/STDOUT secure subprocess bridge
│   ├── utils/
│   │   ├── Response.php              # Standardized JSON response formatting (success/error)
│   │   └── Validator.php             # Input type, range, date & string validation rules
│   └── api/
│       ├── auth/
│       │   ├── login.php             # Session creation & credential verification
│       │   ├── logout.php            # Session destruction & cookie cleanup
│       │   └── me.php                # Authenticated session status & identity payload
│       ├── energy/
│       │   ├── get_monthly.php       # Retrieve 24-month historical consumption data
│       │   ├── get_stats.php         # Aggregate KPI statistics (total, avg, peak, trough)
│       │   └── import_csv.php        # Transactional CSV import for energy data
│       └── predictions/
│           ├── generate.php          # Request ML forecast generation & save
│           ├── get_history.php       # Query historical prediction logs
│           └── get_prediction.php    # Retrieve detailed record by ID with variance stats
├── frontend/
│   ├── css/
│   │   ├── style.css                 # Base theme and legacy resets
│   │   └── app.css                   # EnerVision Design System tokens & components
│   ├── js/
│   │   ├── api.js                    # Comprehensive REST client (Auth, Energy, Predictions)
│   │   ├── app.js                    # Global layout manager, dynamic user header, logout
│   │   ├── dashboard.js              # Historical visualization & analytics controller
│   │   ├── predictions.js            # Prediction generation, chart sync & history controller
│   │   └── energy.js                 # Energy data table inspection & upload controller
│   └── pages/
│       ├── index.html                # Main landing redirector & system gateway
│       ├── login.html                # Secure authentication form
│       ├── dashboard.html            # Historical consumption analytics dashboard
│       ├── predictions.html          # Interactive ML forecasting & scenario generator
│       └── energy.html               # Historical consumption management & CSV upload
├── ml/
│   ├── data/
│   │   └── loader.py                 # Dataset loading, date parsing & schema validation
│   ├── models/
│   │   ├── candidate_model_v2.joblib # Serialized Scikit-learn Ridge regression model
│   │   ├── candidate_pipeline_v2.joblib # Full feature transformation & estimator pipeline
│   │   └── candidate_metadata_v2.json   # Feature list, training bounds, metrics (R2=0.8807)
│   ├── prediction/
│   │   └── predict.py                # Standalone CLI & STDIN JSON streaming inference engine
│   └── training/
│       └── train_candidate.py        # Reproducible model training & artifact export
└── database/
    ├── schema.sql                    # Master DDL database schema with indexes
    └── migrations/
        └── week_11_predictions_update.sql # Idempotent composite unique index migration
```

---

## 3. Data Transformations Across Layer Boundaries

A critical requirement of full application integration is data parity across layer boundaries without loss of precision or silent schema mismatch:

| Concept | Frontend Representation (JS) | PHP Application (DTO / Array) | Database Storage (MySQL) | ML Module (Pandas / Joblib) |
| :--- | :--- | :--- | :--- | :--- |
| **Building ID** | `'Hog_office_Betsy'` (String) | `string $buildingId` | `VARCHAR(50)` NOT NULL | `str` (Verified against metadata) |
| **Meter Type** | `'electricity'` (String) | `string $meterType` | `VARCHAR(20)` NOT NULL | `str` (Target meter) |
| **Period** | `year: 2018`, `month: 7` (Number) | `int $year`, `int $month` | `INT` / `TINYINT` NOT NULL | `int` (Used for cyclical harmonics) |
| **Predicted Value**| `predicted_kwh: 902075.73` (Float) | `float $predictedKwh` | `DECIMAL(12,2)` NOT NULL | `float64` (Raw continuous output) |
| **Actual Value** | `actual_kwh: 911248.15` (Float/Null) | `?float $actualKwh` | `DECIMAL(12,2)` NULL | `float64` (Ground truth evaluation) |
| **Model Version**| `'candidate_model_v2'` (String) | `string $modelName` | `VARCHAR(50)` NOT NULL | `metadata['model_name']` |
| **Timestamp** | ISO 8601 String (`2026-11-01T...`) | `string $created_at` | `DATETIME DEFAULT CURRENT_TIMESTAMP` | System clock UTC/Local string |

---

## 4. Cross-Cutting Concerns

### 4.1 Authentication and Session Security
- Authentication is handled server-side using native PHP session cookies (`PHPSESSID`) configured with `httponly=true` and `samesite=Lax`.
- Passwords are encrypted using PHP `password_hash($password, PASSWORD_BCRYPT)`.
- Protected endpoints invoke `AuthMiddleware::check()` before processing payloads. Unauthenticated requests receive HTTP 401 with standard JSON envelope `{"success": false, "error": "Authentication required"}`.
- Role-based authorizations (`Admin`, `Analyst`) are enforced via `AuthMiddleware::requireRole(['admin'])`.

### 4.2 Security in Python Process Invocation
- Untrusted user input is **never** concatenated into shell command strings.
- Requests pass through `Validator::intRange($horizon, 1, 12)` before reaching `PythonPredictionBridge`.
- The bridge writes structured JSON directly to the process STDIN stream (`proc_open`), completely bypassing Windows command-line string limits (`cmd.exe` 8,191-character limit) and command injection vectors.
- If Python terminates with a non-zero exit code or encounters an uncaught exception, internal filesystem paths and tracebacks are intercepted and logged to local server logs while the user receives a sanitized error message: `Prediction generation failed. Please consult the system administrator.`

### 4.3 Database Integrity & Idempotent Upsert
- Predictions feature a composite unique key: `UNIQUE KEY unique_pred_building_meter_year_month (building_id, meter_type, prediction_year, prediction_month)`.
- When an analyst generates a forecast for an already computed period, `PredictionService::saveOrUpdatePrediction()` executes an atomic `INSERT ... ON DUPLICATE KEY UPDATE`.
- This updates `predicted_consumption_kwh`, `model_name`, `metadata`, and `created_at` in place without incrementing auto-increment gaps, duplicating records, or altering existing IDs.

