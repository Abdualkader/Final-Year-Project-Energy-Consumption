# EnerVision — End-to-End Workflow & Request Lifecycle (Week 12)

> **Document:** `docs/week-12/end_to_end_workflow.md`  
> **System Name:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Key Integration:** Browser UI ──► PHP API ──► Python ML Subprocess ──► MySQL Database ──► Live Chart & History  

---

## 1. Overview of Primary System Workflows

The integrated EnerVision system orchestrates three core end-to-end user workflows:

1. **Authentication & Session Lifecycle Workflow:** Secures protected views and attaches authenticated user context to every transaction.
2. **Historical Energy Analytics Workflow:** Retrieves and aggregates 24 months of real BDG2 electricity meter records from MySQL into interactive dashboard metrics and time-series charts.
3. **Machine Learning Prediction Generation Workflow:** Coordinates the browser UI, PHP application services, Python inference subprocess, and MySQL persistence to calculate, store, and visualize multi-month forecasts.

---

## 2. Machine Learning Prediction Lifecycle (Step-by-Step)

The prediction workflow connects all four layers of the EnerVision architecture. The following sequence diagram illustrates the complete execution path:

```mermaid
sequenceDiagram
    autonumber
    actor User as Energy Analyst / Admin
    participant UI as Browser (predictions.html / predictions.js)
    participant API as PHP API (generate.php)
    participant Auth as AuthMiddleware
    participant Svc as PredictionService
    participant Bridge as PythonPredictionBridge
    participant Sub as Python Subprocess (predict.py)
    participant ML as EnergyPredictor & Model v2
    participant DB as MySQL (predictions table)

    User->>UI: Selects horizon (e.g., 6 months) & clicks "Generate Forecast"
    UI->>UI: Disables submit button & activates loading spinner
    UI->>API: POST /backend/api/predictions/generate.php {building_id, meter_type, horizon: 6}
    API->>Auth: AuthMiddleware::check()
    Auth-->>API: Session valid (User authenticated)
    API->>Svc: generateAndSavePrediction("Hog_office_Betsy", "electricity", 6)
    Svc->>Bridge: runPredictionPipeline("Hog_office_Betsy", "electricity", 2018, 1, 6)
    Bridge->>Bridge: Encode request JSON payload
    Bridge->>Sub: proc_open("python -m ml.prediction.predict") + write to STDIN
    Sub->>ML: EnergyPredictor.load_model()
    ML-->>Sub: candidate_pipeline_v2.joblib loaded
    Sub->>ML: Predict iterative sequence (2018-01 through 2018-06)
    ML-->>Sub: Calculated 6-month continuous predictions (kWh)
    Sub-->>Bridge: Emits structured JSON to STDOUT
    Bridge->>Bridge: Close pipes and check process exit code (0 = success)
    Bridge-->>Svc: Decoded prediction result array
    loop For each predicted month (1..6)
        Svc->>DB: INSERT INTO predictions ... ON DUPLICATE KEY UPDATE
        DB-->>Svc: Row inserted or updated in place
    end
    Svc-->>API: Return array of saved predictions with KPIs & variance stats
    API-->>UI: HTTP 200 OK {success: true, data: {predictions: [...], summary: {...}}}
    UI->>UI: Update KPI summary cards (Total kWh, Monthly Avg, Peak, Trough)
    UI->>UI: Re-render Chart.js timeline with historical actuals (solid) & forecasts (dashed)
    UI->>UI: Prepend new predictions to interactive history table
    UI->>User: Displays success toast: "Forecast successfully generated for 6 months."
```

### 2.1 Detailed Stage Breakdown

#### Stage 1: User Initiation & UI Guarding (`predictions.js`)
* The user navigates to `/frontend/pages/predictions.html` and selects a forecast horizon (between 1 and 12 months) for building `Hog_office_Betsy`.
* When clicking **Generate Forecast**, the event listener validates client-side input bounds.
* The submit button is immediately disabled and a spinning indicator is displayed: `button.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Generating Forecast...'`.
* Any previous error or warning banners are hidden to prevent UI confusion.

#### Stage 2: HTTP Transport & Session Verification (`generate.php`)
* `PredictionApi.generate(horizon, buildingId, meterType)` issues an asynchronous `fetch()` call with `credentials: 'include'`.
* The endpoint `/backend/api/predictions/generate.php` executes `AuthMiddleware::check()`.
* If the user is unauthenticated or the session expired, PHP immediately aborts execution with HTTP 401 (`{"success": false, "error": "Authentication required"}`).
* Request parameters are parsed from `php://input` and validated against allowed building, meter, and horizon ranges (1 to 12).

#### Stage 3: Domain Service & Process Bridge (`PredictionService.php`)
* `PredictionService::generateAndSavePrediction()` computes the target horizon timeline starting from January 2018 (immediately succeeding the 24-month historical observation period ending December 2017).
* `PythonPredictionBridge::runPredictionPipeline()` is invoked.
* Rather than building shell strings, the bridge configures a descriptor spec:
  ```php
  $descriptors = [
      0 => ['pipe', 'r'], // STDIN (JSON payload)
      1 => ['pipe', 'w'], // STDOUT (JSON output)
      2 => ['pipe', 'w']  // STDERR (Diagnostic logs)
  ];
  ```
* The process is spawned via `proc_open()` executing `python -m ml.prediction.predict`.
* The JSON payload containing `{"building_id": "Hog_office_Betsy", "meter_type": "electricity", "year": 2018, "month": 1, "periods": 6}` is streamed into STDIN and the pipe is flushed and closed.

#### Stage 4: Scientific ML Subprocess Execution (`predict.py`)
* Python reads the raw JSON from `sys.stdin`.
* The `EnergyPredictor` class loads `candidate_pipeline_v2.joblib` and `candidate_metadata_v2.json`.
* Feature engineering executes:
  - Cyclical harmonics: $\sin(2\pi \cdot m / 12)$ and $\cos(2\pi \cdot m / 12)$
  - Calendar attributes: days in month, working days, weekend days
  - Seasonal cooling/heating degree proxy indicators
  - Lag features extracted from the authentic historical database baseline
* The Scikit-learn Ridge estimator computes closed-form forecasts:
  - 2018-01: $181,374.44\text{ kWh}$ (winter heating baseline)
  - 2018-02: $183,923.11\text{ kWh}$
  - 2018-03: $310,488.29\text{ kWh}$
  - 2018-04: $495,120.85\text{ kWh}$
  - 2018-05: $720,834.12\text{ kWh}$
  - 2018-06: $889,451.60\text{ kWh}$ (summer peak surge)
* Results are structured into a JSON response envelope and flushed to STDOUT.
* Python terminates cleanly with exit code 0.

#### Stage 5: Database Persistence & Idempotency (`predictions` table)
* `PythonPredictionBridge` reads STDOUT, closes the output pipes, and inspects `proc_close($process)`.
* `PredictionService::saveOrUpdatePrediction()` loops over each predicted month.
* An atomic MySQL query is executed using PDO prepared statements:
  ```sql
  INSERT INTO predictions 
    (building_id, meter_type, prediction_year, prediction_month, 
     predicted_consumption_kwh, model_name, metadata, created_at)
  VALUES 
    (:building_id, :meter_type, :year, :month, :kwh, :model, :meta, NOW())
  ON DUPLICATE KEY UPDATE
    predicted_consumption_kwh = VALUES(predicted_consumption_kwh),
    model_name                = VALUES(model_name),
    metadata                  = VALUES(metadata),
    created_at                = VALUES(created_at);
  ```
* If a prediction for that building, meter, year, and month already exists, it is updated in-place without generating duplicate rows or primary key increments.

#### Stage 6: Frontend Dual-Series Synchronization & Feedback (`predictions.js`)
* The frontend receives the standard JSON envelope with HTTP 200:
  ```json
  {
    "success": true,
    "data": {
      "predictions": [...],
      "count": 6,
      "summary": {
        "total_kwh": 2781192.41,
        "avg_monthly_kwh": 463532.07,
        "peak_kwh": 889451.60,
        "trough_kwh": 181374.44
      }
    }
  }
  ```
* **KPI Metric Cards:** Live widgets for Total Projected kWh, Monthly Average, Peak Demand, and Minimum Demand update dynamically.
* **Dual-Series Chart:** Historical measured observations (solid blue line) are plotted continuously alongside the new ML predictions (dashed amber line), providing unambiguous visual distinction between factual history and statistical forecasts.
* **History Table:** The table is updated with badges for each month, formatted kWh figures, model names, and clickable "View Details" buttons opening an inspection modal.

---

## 3. Historical Data & Dashboard Workflow

```mermaid
sequenceDiagram
    autonumber
    actor User as Energy Analyst / Admin
    participant UI as Browser (dashboard.html / dashboard.js)
    participant API as PHP API (get_monthly.php / get_stats.php)
    participant Svc as EnergyDataService
    participant DB as MySQL (energy_data table)

    User->>UI: Navigates to Dashboard page
    UI->>UI: Display skeleton loaders on KPI cards and chart canvases
    par Fetch Historical Monthly Records
        UI->>API: GET /backend/api/energy/get_monthly.php?building_id=Hog_office_Betsy&meter_type=electricity
        API->>Svc: getMonthlyEnergyData("Hog_office_Betsy", "electricity")
        Svc->>DB: SELECT * FROM energy_data WHERE ... ORDER BY reading_year, reading_month
        DB-->>Svc: 24 authentic monthly records (2016-01 through 2017-12)
        Svc-->>API: Structured array of 24 records
        API-->>UI: HTTP 200 {success: true, data: [...]}
    and Fetch Aggregate Statistics
        UI->>API: GET /backend/api/energy/get_stats.php?building_id=Hog_office_Betsy&meter_type=electricity
        API->>Svc: getEnergyStatistics("Hog_office_Betsy", "electricity")
        Svc->>DB: Aggregates SUM, AVG, MIN, MAX from energy_data
        DB-->>Svc: Aggregate statistics object
        Svc-->>API: Summary metrics
        API-->>UI: HTTP 200 {success: true, data: {total_kwh: 11475365.26, ...}}
    end
    UI->>UI: Populate 24-month consumption chart (Chart.js Bar/Line)
    UI->>UI: Update Annual Total, Monthly Average, Peak Month (Jul 2017: 911,248 kWh)
    UI->>UI: Hide skeleton loaders
```

---

## 4. Error Handling & Recovery Lifecycles

EnerVision guarantees graceful degradation across all failure modes:

| Failure Mode | Trigger / Cause | Handled By | System Response & UI Behavior |
| :--- | :--- | :--- | :--- |
| **Session Expired** | User session cookie timed out or absent | `AuthMiddleware` | HTTP 401 JSON; UI clears cached credentials and redirects to `/frontend/pages/login.html` with return URL. |
| **Invalid Horizon** | User requests horizon $< 1$ or $> 12$ | `Validator` | HTTP 422 JSON; UI displays inline alert: *"Forecast horizon must be an integer between 1 and 12 months."* |
| **Missing Model Artifact**| `.joblib` file missing or unreadable | `predict.py` | Python exits with code 1; Bridge captures error, logs details to server log, and returns HTTP 500 with user-safe message. |
| **Database Unavailable** | MySQL daemon terminated or port blocked | `Database::getInstance()` | Catches `PDOException`, returns HTTP 500 JSON without leaking connection credentials or SQL queries. |
| **Invalid CSV Format** | User uploads malformed energy CSV | `EnergyDataService` | Import transaction rolls back cleanly (`ROLLBACK`), reporting exact row numbers and validation reasons. |

