# EnerVision — Project Overview & Academic Capstone Summary

> **Document:** `docs/project_overview.md`  
> **System Name:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Target Building:** `Hog_office_Betsy` ($23,175\text{ m}^2$ Commercial Office Facility)  
> **Dataset Source:** Building Data Genome Project 2 (BDG2)  
> **Milestone:** Final Graduation Release (Week 14)  

---

## 1. Problem Statement

Commercial office facilities account for a substantial portion of global electrical energy consumption. In modern office environments, space cooling and heating ventilation systems (HVAC) generate severe seasonal demand fluctuations:

* **Summer Cooling Demand Surge:** In hot summer months (June–August), intensive air conditioning elevates monthly electricity consumption above $900,000\text{ kWh}$—a greater than $4.5\times$ surge over winter baseline consumption ($\approx 180,000\text{ kWh}$).
* **Tariff Penalties & Grid Stress:** Commercial electrical utilities levy severe peak-demand charges on facilities based on their maximum monthly kilowatt draws. Inability to forecast upcoming monthly demand leads to unexpected utility penalties, suboptimal chiller staging, and budgeting volatility.
* **Limitations of Existing Tools:** Existing commercial building management systems (BMS) are either costly enterprise microservice suites requiring extensive cloud infrastructure, or opaque black-box deep learning pipelines that lack explainability, require high compute resources, and suffer from inference drift.

**EnerVision solves this challenge** by providing a clean, self-contained, locally deployable Three-Layer Monolith that combines historical sensor management, interactive visual analytics, and an explainable machine learning forecasting engine tailored to commercial office electrical load profiles.

---

## 2. Project Objectives

The primary engineering and scientific objectives achieved across the 14-week lifecycle include:

1. **Empirical Dataset Curation (Weeks 1–3):**
   - Extract, clean, and validate 24 continuous calendar months of hourly electricity meter readings from the open-access Building Data Genome Project 2 (BDG2).
   - Ensure 100% data completeness (17,544 valid sensor hours) with zero fabricated readings or synthetic interpolations.
2. **Relational Database Design (Week 4):**
   - Design and deploy an optimized MySQL 8.0 InnoDB database with primary keys, unique composite indexes, and foreign keys ensuring referential integrity and zero data loss.
3. **Application & API Architecture (Week 5):**
   - Implement native PHP 8.2 MVC domain services (`EnergyDataService`, `PredictionService`, `UserService`, `CsvImportService`) using strict PDO prepared statements, BCrypt credential hashing, and standardized JSON envelopes.
4. **Responsive Presentation Layer (Weeks 6–8):**
   - Construct an accessible web user interface with Bootstrap 5.3.3, modular JavaScript (ES6+), and Chart.js 4.4 providing interactive time-series exploration, multi-metric filtering, and KPI summaries.
5. **Machine Learning Pipeline (Weeks 9–10):**
   - Engineer cyclical trigonometric features ($\sin$, $\cos$), calendar structure, and historical lag indicators to train and evaluate multiple estimators (Naive, Linear Regression, Ridge, Random Forest).
   - Select Candidate Model v2 (Ridge Regularized Linear Regression, $R^2 = 0.8807$, $\text{MAE} = 81,003\text{ kWh}$) as the optimal balance of accuracy, determinism, and explainability.
6. **Subprocess ML Bridge & Idempotent Upsert (Weeks 11–12):**
   - Connect the PHP backend to the Python scientific module via a sandboxed `proc_open` STDIN/STDOUT JSON streaming bridge, eliminating command injection and shell string limits.
   - Enforce idempotent persistence via `INSERT ... ON DUPLICATE KEY UPDATE` on `(building_id, meter_id, prediction_year, prediction_month)`.
7. **Quality Assurance & Verification (Weeks 13–14):**
   - Execute 276 automated regression and integration tests achieving a 100% pass rate.
   - Harden the system against SQL injection, command injection, and information disclosure.

---

## 3. Scope & Academic Boundaries

To ensure depth of software engineering analysis and guarantee that the system can be deployed and demonstrated on standard student workstations without cloud dependencies:

* **Target Subject:** Strictly **ONE** commercial office building (`Hog_office_Betsy`) measuring $23,175\text{ m}^2$.
* **Utility Meter:** Primary `electricity` meter measuring continuous load in kilowatt-hours ($\text{kWh}$).
* **Historical Observation Window:** January 1, 2016 through December 31, 2017 (24 months, 17,544 hours).
* **Forecasting Horizon:** 1 to 12 months ahead (calendar year 2018).
* **Excluded Architectural Complexity:** Prohibited microservices, Kubernetes clusters, Docker Swarm, Kafka message queues, cloud-only vendor locks, and multi-tenant enterprise billing.

---

## 4. Key Performance Indicators & Results

| Dimension | Metric | Authentic Result |
| :--- | :--- | :--- |
| **Historical Baseline Volume** | Total 2-Year Electricity | **$11,475,365.26\text{ kWh}$** |
| **Monthly Consumption Range** | Minimum vs. Maximum | **$156,762.62\text{ kWh}$** (Dec 2017) to **$1,002,230.32\text{ kWh}$** (Jul 2016) |
| **Selected ML Model** | Architecture | **Ridge Regularized Linear Regression ($\alpha=1.0$)** |
| **Model Goodness of Fit** | Coefficient of Determination ($R^2$) | **$0.8807$** |
| **Mean Absolute Error** | Prediction Uncertainty ($\text{MAE}$) | **$81,003.52\text{ kWh}$** ($\text{MAPE} = 15.69\%$) |
| **Ground Truth Test (Jul 2017)**| Actual: $911,248.15\text{ kWh}$ vs. Pred: $902,075.73\text{ kWh}$ | **$1.01\%$ Error** ($\Delta = -9,172.42\text{ kWh}$) |
| **Database Response Latency** | Query Execution | **$18\text{ ms} - 45\text{ ms}$** across all endpoints |
| **Inference Bridge Latency** | 12-Month Projection Execution | **$680\text{ ms}$** |
| **Test Suite Coverage** | Automated Pass Rate | **276 / 276 Tests Passed (100%)** |

