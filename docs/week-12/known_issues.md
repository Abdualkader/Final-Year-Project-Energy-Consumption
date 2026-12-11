# EnerVision — Scope Boundaries, System Assumptions & Known Limitations (Week 12)

> **Document:** `docs/week-12/known_issues.md`  
> **System Name:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Milestone:** Week 12 Full Application Integration  

---

## 1. Academic Scope Discipline & System Boundaries

In strict alignment with the project charter, graduation specifications, and prime directives defined in `AGENTS.md` and `PROJECT_REFERENCE.md`, EnerVision is deliberately scoped as an academic-grade software engineering capstone:

### 1.1 Strict Single-Building Scope
* **Target Building:** `Hog_office_Betsy` ($23,175\text{ m}^2$ commercial office building from the Building Data Genome Project 2).
* **Primary Meter:** `electricity` meter measuring continuous electrical consumption in kilowatt-hours ($\text{kWh}$).
* **Historical Baseline:** 24 continuous calendar months (January 1, 2016 through December 31, 2017), representing 17,544 valid hourly records aggregated into 24 verified monthly totals ($11,475,365.26\text{ kWh}$ aggregate).
* **Explicit Exclusions:** Multi-building enterprise multi-tenancy, multi-site energy trading, water/gas meter aggregation, and campus microgrids are intentionally excluded to maintain high software quality and depth of analysis on the primary subject.

### 1.2 Prohibited Architectural Complexity
To ensure complete testability and maintainability on a local workstation without enterprise hosting costs:
* **Excluded:** Microservices architectures, Kubernetes orchestration, Docker Swarm, Apache Kafka, Celery/Redis queues, complex cloud vendor services (AWS SageMaker, Google Vertex AI).
* **Enforced:** Clean Three-Layer Monolith (Bootstrap 5 frontend, PHP 8.2 PDO MVC backend, MySQL 8.0/InnoDB database, Scikit-learn Python ML module).

---

## 2. Machine Learning & Forecasting Assumptions

### 2.1 Climate & Weather Feature Modeling
* **Historical Ground Truth:** The model's historical training dataset includes actual outdoor air temperatures ($^\circ\text{C}$) recorded at the local weather station for `Hog_office_Betsy`.
* **Future Forecast Period (2018):** In local development and absent a live real-time meteorological API feed, future weather regressors (monthly mean outdoor temperature, heating degree hours, and cooling degree hours) are derived using **seasonal climate normals** based on the 2-year observed monthly averages.
* **Impact:** This approach reliably captures the building's strong summer cooling demand surge ($900,000+\text{ kWh}$ in July/August vs $180,000\text{ kWh}$ in January/February) while remaining robust against missing external weather APIs.

### 2.2 Forecast Horizon Limits (1 to 12 Months)
* **Supported Horizon:** 1 to 12 months ahead (full calendar year 2018).
* **Horizon Bound Rationale:** The candidate model relies on cyclical harmonics ($\sin$, $\cos$), calendar structure, and historical lag features ($\text{lag}_1$, $\text{lag}_{12}$). In multi-month iterative forecasting beyond 12 months, recursive predictions would feed into subsequent lag features without ground-truth calibration, causing uncertainty and variance compounding. For this reason, the frontend and API strictly enforce a maximum horizon limit of 12 months.

### 2.3 Point Estimates vs. Prediction Intervals
* **Model Type:** Scikit-learn Ridge Regularized Linear Regression (`candidate_model_v2.joblib`, $R^2 = 0.8807$, $\text{MAE} = 81,003\text{ kWh}$, $\text{MAPE} = 15.69\%$).
* **Point Estimation:** The model produces mathematically sound, deterministic closed-form point predictions.
* **No Fabricated Uncertainty Bands:** In accordance with the project rule against data fabrication, EnerVision **does not** generate synthetic confidence intervals or pseudo-Gaussian error envelopes. Future extensions in Week 13/14 may incorporate empirical quantile regression or bootstrap residuals if explicitly required by the academic committee.

---

## 3. Database Integrity & Concurrency Semantics

### 3.1 Idempotent Duplicate Handling
* **Unique Constraint:** `predictions` table defines `UNIQUE KEY unique_pred_building_meter_year_month (building_id, meter_type, prediction_year, prediction_month)`.
* **In-Place Upsert:** Repeated prediction requests for the same calendar month execute `INSERT INTO predictions ... ON DUPLICATE KEY UPDATE`.
* **Behavior:** Retrying a forecast updates the existing prediction record in place with the latest model name, execution timestamp, and metadata. This prevents duplicate rows, eliminates primary key sequence exhaustion, and guarantees data integrity.

### 3.2 Transaction Isolation in Automated Testing
* **MySQL Default Isolation:** MySQL InnoDB defaults to `REPEATABLE READ`.
* **Observed Phenomenon:** Long-running Python test clients (e.g. `pytest` fixtures) that perform multiple queries within a single connection will read from their initial transaction snapshot and may not observe rows committed by independent PHP web server processes unless an explicit `db_conn.commit()` or `db_conn.rollback()` is executed.
* **Mitigation:** All automated test fixtures in `tests/test_full_system_integration.py` explicitly invoke `db_conn.commit()` before asserting on database records modified by the web server.

---

## 4. Local Environment Considerations

### 4.1 XAMPP Default Port & Credentials
* The default database configuration in `backend/config/database.php` assumes standard local development settings:
  * Host: `localhost` (Port `3306`)
  * User: `root`
  * Password: `""` (Empty string, standard XAMPP default)
* In production or customized environments, credentials can be overridden via system environment variables (`DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASS`, `DB_NAME`).

### 4.2 Python Path Resolution on Windows
* The application invokes Python via `backend/config/app.php` using `'python_path' => 'python'`.
* On Windows systems with multiple Python installations or where Python is not in the system `PATH`, this setting should be adjusted to point directly to the target Python binary (e.g., `C:\Users\<user>\AppData\Local\Programs\Python\Python313\python.exe` or a virtual environment `venv\Scripts\python.exe`).

---

## 5. UI/UX & Client-Side Considerations

### 5.1 Chart.js Canvas Rendering
* The prediction timeline renders on an HTML5 `<canvas>` element using Chart.js 4.4.
* If JavaScript is disabled or canvas hardware acceleration is blocked by the browser, a fallback HTML table displays all predicted values with exact numeric precision, dates, and units.

### 5.2 Responsive Layout
* The user interface has been tested across desktop (1920×1080, 1366×768), tablet (768×1024), and mobile (375×667) screen viewports.
* On smaller screens, the dual-series chart adjusts aspect ratios and stacks KPI summary widgets vertically to maintain legibility.

