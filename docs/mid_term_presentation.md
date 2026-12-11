# EnerVision — Mid-Term Evaluation Presentation

**System Name:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
**Academic Milestone:** Mid-Term Evaluation / Progress Defense (Week 6 Complete / 14-Week Lifecycle)  
**Target Audience:** Academic Evaluation Committee / Project Supervisors  
**Architecture:** Three-Layer Monolith (Bootstrap 5 + PHP PDO + MySQL + Python Scikit-learn)  
**Target Facility:** `Hog_office_Betsy` — Commercial Office Building ($23,175.3\text{ m}^2$), BDG2 Dataset  

---

## Presentation Structure Overview

| Slide # | Topic Area | Focus & Deliverable |
| :---: | :--- | :--- |
| **01** | **Title Slide** | Project Title, Candidate & Supervisors, Academic Context |
| **02** | **Project Overview & Objectives** | Problem Statement, Scope Discipline, Single-Building Focus |
| **03** | **Topic 1: System Architecture & Design Implementation** | Three-Layer Monolith, Component Boundaries, Communication Protocols |
| **04** | **Topic 2: Core Functionality Implementation** | Data Preprocessing, Monthly Aggregation, Energy Insights |
| **05** | **Topic 3: Backend & Database Implementation** | PHP PDO Clean MVC, Models/Services, MySQL Schema & Security |
| **06** | **Topic 4: Frontend / UI Implementation** | Bootstrap 5 Layout, Chart.js Analytics, Modular Responsive Views |
| **07** | **Topic 5: Testing Strategy & Methodology** | Dual-Tier Testing (PHP PDO Services + Python Pytest), Test Matrix |
| **08** | **Topic 6: Testing Results & Bug Fixing** | 66 Automated Tests (100% Pass Rate), Fixed Issues & Hardening |
| **09** | **Topic 7: System Integration Status** | UI-API-DB Flow, Data Pipeline Seeding, ML Bridge Interface |
| **10** | **Topic 8: Deployment Readiness** | Turnkey XAMPP Local Stack, Reproducibility, Zero Cloud Lock-in |
| **11** | **Topic 9: Achieved Milestones & Current Progress** | Weeks 1–6 Completed Deliverables, Status vs. 14-Week Plan |
| **12** | **Topic 10: Remaining Work & Plan to Completion** | Weeks 7–14 Roadmap, ML Pipeline, Final Defense Schedule |
| **13** | **Summary & Defense Q&A** | Project Highlights, Academic Integrity, Open Discussion |

---

## Slide 1: Title Slide

### Slide Content
* **System Name:** **EnerVision**
* **Subtitle:** Smart Web-Based Energy Consumption Prediction System
* **Context:** Senior Graduation Project — Mid-Term Progress Defense
* **Institution:** Department of Computer Science / Information Systems
* **Presenter(s):** Student Name(s) / Graduation Project Team
* **Supervisor:** Academic Project Supervisor
* **Date:** Academic Year 2026/2027

### Visual Suggestions
* Clean high-contrast title banner with project logo or clean tech icon (lightning bolt / energy analytics glyph).
* University and department official branding.

### Presenter Notes / Speaking Script
> *"Good morning, esteemed committee members and supervisor. Today, I am proud to present the mid-term progress for **EnerVision**, a smart web-based energy consumption prediction system developed for our university graduation project. Over the past six weeks, we have laid a solid, academically rigorous foundation—transforming raw, empirical building energy data into a functional three-tier web application, complete with a verified relational database, robust backend services, interactive frontend dashboards, and a 100% verified automated testing suite. Today's presentation covers our architectural decisions, implemented functionalities, empirical testing outcomes, and our structured roadmap to final completion."*

---

## Slide 2: Project Overview & Objectives

### Slide Content
* **The Problem:** Modern non-residential facility managers lack accessible, local, explainable tools to track historical electricity demand and predict future monthly utility requirements without costly enterprise subscriptions.
* **The EnerVision Solution:**
  * Clean, lightweight web application for single-building electricity management.
  * Direct ingestion of real-world energy datasets from the **Building Data Genome Project 2 (BDG2)**.
  * Machine learning forecasting engine for future monthly consumption ($\text{kWh}$).
* **Academic Scope Discipline (Anti-Patterns Prohibited):**
  * **Strictly One Non-Residential Building:** Focus on `Hog_office_Betsy` ($23,175.3\text{ m}^2$ office).
  * **Zero Synthetic Data:** 100% empirical real-world readings (Miller et al., *Nature Scientific Data*, 2020).
  * **No Cloud / Microservices Bloat:** Fully functional on standard local environments (XAMPP).

### Visual Suggestions
* High-level concept diagram: `BDG2 Raw Meter Data` $\rightarrow$ `Cleaning & Aggregation` $\rightarrow$ `MySQL Storage` $\rightarrow$ `PHP/Bootstrap Dashboard` $\rightarrow$ `ML Forecasting`.
* Callout box emphasizing **Zero Data Fabrication**.

### Presenter Notes / Speaking Script
> *"To ensure academic integrity and realistic engineering, EnerVision adheres strictly to bounded graduation project constraints. Rather than attempting a complex multi-tenant enterprise system, we deliberately focus on **one single non-residential building**—specifically, an authentic commercial office building named `Hog_office_Betsy` from the peer-reviewed Building Data Genome Project 2. We explicitly prohibit fabricated data; every figure in our database reflects actual electricity consumption over two complete calendar years. Our goal is to provide facility managers with a transparent, local, explainable tool to monitor trends and forecast future monthly consumption."*

---

## Slide 3: System Architecture & Design Implementation

### Slide Content
* **Architectural Style:** Clean **Three-Layer Monolith** (Separation of Concerns).
* **Layer Decomposition:**
  1. **Presentation Layer:** HTML5, CSS3, ES6 JavaScript, Bootstrap 5, Chart.js.
  2. **Application & Business Layer:**
     * **PHP 8.2 Backend:** Clean MVC pattern, native PDO with parameterized prepared statements.
     * **Domain Models:** `User`, `EnergyData`, `Prediction`.
     * **Business Services:** `EnergyDataService`, `UserService`, `PredictionService`.
     * **Cross-Cutting Concerns:** `AuthMiddleware`, `Validation` engine, `Response` envelopes.
  3. **Data Layer:** MySQL (InnoDB), UTF-8 MB4, relational constraints, foreign keys, performance indexes.
  4. **Machine Learning Pipeline (Sub-System):** Python 3.13 (Pandas, NumPy, Scikit-learn) executed via decoupled CLI/JSON subprocesses.

### Architectural Diagram (Mermaid)
```
┌────────────────────────────────────────────────────────┐
│                   PRESENTATION LAYER                   │
│   Bootstrap 5 UI • Chart.js Trends • Data Management   │
└───────────────────────────┬────────────────────────────┘
                            │ HTTP GET/POST (JSON Envelopes)
                            ▼
┌────────────────────────────────────────────────────────┐
│                   APPLICATION LAYER                    │
│   PHP Backend (Controllers, Services, AuthMiddleware)  │
│                           │                            │
│                           ▼ (CLI Subprocess Bridge)    │
│   Python ML Module (Pandas, NumPy, Scikit-learn)       │
└───────────────────────────┬────────────────────────────┘
                            │ Parameterized PDO Queries
                            ▼
┌────────────────────────────────────────────────────────┐
│                      DATA LAYER                        │
│            MySQL Database (InnoDB Engine)              │
│       users • energy_data • predictions • reports      │
└────────────────────────────────────────────────────────┘
```

### Visual Suggestions
* Clean 3-tier architectural diagram highlighting technologies at each level.
* Data flow arrows indicating strictly decoupled communication.

### Presenter Notes / Speaking Script
> *"Our architectural design strictly follows a classical Three-Layer Monolithic pattern. We intentionally avoided unnecessary microservices or heavy framework abstractions like Laravel or Django to ensure complete control, high auditability, and minimal execution overhead. The presentation layer uses Bootstrap 5 and Chart.js. The application layer features a clean, object-oriented PHP architecture where controllers delegate strictly to domain service classes. The data layer utilizes MySQL with the InnoDB engine. Crucially, the Python machine learning module is decoupled from the web server, communicating via a clean CLI JSON subprocess bridge. This ensures security, performance, and clear boundaries between our analytical and transactional workloads."*

---

## Slide 4: Core Functionality Implementation

### Slide Content
* **Phase 1: Real-World Dataset Extraction (BDG2):**
  * Screened 1,636 buildings across 19 international sites.
  * Selected `Hog_office_Betsy`: $17,544$ continuous hourly electricity measurements spanning 2016 and 2017.
  * Verified data quality: **0.0% missing values**, **0.0% zero readings**, **0.0% negative values**.
* **Phase 2: Data Cleaning & Preprocessing Pipeline:**
  * Implemented [`ml/preprocessing/preprocess_electricity.py`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/ml/preprocessing/preprocess_electricity.py).
  * Validated timestamp monotonicity, daylight saving adjustments, and physical units ($\text{kWh}$).
* **Phase 3: Monthly Cumulative Aggregation:**
  * Aggregated $17,544$ hourly points into **24 discrete monthly totals** ($11,475,365.26\text{ kWh}$ total 2-year demand).
  * Feature engineering: cyclical month encodings ($\sin/\cos$), seasonal quarters, baseline load indicators.
  * Peak demand: July 2016 ($1,002,230\text{ kWh}$) vs. Winter baseline: December 2017 ($202,201\text{ kWh}$).

### Visual Suggestions
* Monthly trend chart screenshot from `data/exploration/monthly_consumption_trend.png`.
* Table comparing 2016 vs. 2017 monthly figures demonstrating the clear summer cooling peak.

### Presenter Notes / Speaking Script
> *"In terms of core analytical functionality, our progress is rooted in empirical data science. In Weeks 1 through 3, we extracted and validated 17,544 continuous hourly measurements for our selected commercial building. Through our automated Python preprocessing pipeline, we confirmed zero missing data points and zero sensor drops. We aggregated these readings into 24 distinct monthly periods totaling approximately 11.48 gigawatt-hours of electricity. Notice the clear seasonal bell curve: electricity demand surges by nearly 4.5 times in summer due to central air conditioning loads in this 23,000 square meter office. This physical repeatability makes our dataset exceptionally suited for machine learning regression."*

---

## Slide 5: Backend & Database Implementation

### Slide Content
* **Database Architecture (MySQL 8 / MariaDB InnoDB):**
  * `users`: Role-based authentication (`admin`, `user`), unique email indexing, BCrypt security.
  * `energy_data`: 14 columns storing monthly energy readings, stats, min/max demand, and audit dates.
  * `predictions`: Prepared schema for ML inference outputs, forecast periods, and model metadata.
  * `reports`: User-generated report metadata with foreign key cascade relationships.
  * **Relational Integrity:** Unique composite key `(building_id, meter_id, year, month)` preventing duplicate entries.
* **PHP Backend Layer (Native OOP / PDO):**
  * **Singleton Connection Manager:** Dedicated [`backend/config/database.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/config/database.php).
  * **Zero SQL Concatenation:** `ATTR_EMULATE_PREPARES => false`, 100% native server-side prepared statements.
  * **Service Pattern:** `EnergyDataService` encapsulates full CRUD, range filtering, and statistical summaries.
  * **Security & Auth:** `AuthMiddleware` session protection, HTTP-only session cookies, BCrypt hashing.
  * **Validation Engine:** Strict sanitization, type validation, boundary checks, and uniform JSON response envelopes.

### Backend Endpoints Table
| Endpoint | Method | Functionality |
| :--- | :---: | :--- |
| `/backend/api/energy/index.php` | `GET` | List records, filter by year/month, aggregate stats |
| `/backend/api/energy/create.php` | `POST` | Create new energy record with duplicate checking |
| `/backend/api/energy/update.php` | `POST` | Update existing record with numeric validation |
| `/backend/api/energy/delete.php` | `POST` | Safely remove energy record |
| `/backend/api/users/` | `GET/POST` | User retrieval and secure registration |
| `/backend/api/predictions/` | `GET/POST` | Forecast persistence and retrieval |

### Presenter Notes / Speaking Script
> *"Our backend and database implementation represents a robust engineering achievement. The MySQL database features four normalized InnoDB tables with explicit composite indexes and foreign keys to prevent data anomalies. In the backend, we engineered a clean PHP service architecture with zero external framework dependencies. We strictly enforce native server-side prepared statements with PDO emulation disabled, completely eliminating SQL injection vectors. The `EnergyDataService` handles all database transactions, filtering, and summary calculations, while our custom validation engine ensures all API inputs are sanitized before persistence."*

---

## Slide 6: Frontend / User Interface Implementation

### Slide Content
* **Design Philosophy:** Responsive, accessible, uncluttered, professional dashboard built on **Bootstrap 5**.
* **Page Hierarchy:**
  1. **Landing Page (`index.html`):** Executive project summary, key statistics, quick navigation.
  2. **Dashboard (`pages/dashboard.html`):** Real-time KPI summary cards, 24-month interactive energy trend chart (Chart.js), quick metric breakdown.
  3. **Energy Data Management (`pages/energy-data.html`):** Historical data table with year filtering, summary stats, record modification modal.
  4. **Predictions View (`pages/predictions.html`):** Interface prepared for ML inference execution and forecasting display.
  5. **Reports View (`pages/reports.html`):** Comparative analytics views and downloadable reporting summaries.
  6. **Authentication (`pages/login.html`):** Responsive login portal with input validation and session feedback.
* **Client-Side Architecture:**
  * Clean ES6 modular JavaScript (`api.js`, `app.js`, `dashboard.js`, `energy-data.js`).
  * Asynchronous AJAX data fetching with dynamic UI loading states and toast notifications.

### Visual Suggestions
* Screenshots of the **EnerVision Dashboard** with the Chart.js seasonal curve and KPI cards.
* Screenshot of the **Energy Data Management table** showing filtering controls.

### Presenter Notes / Speaking Script
> *"For the frontend, we created an intuitive, responsive user interface utilizing Bootstrap 5 and Chart.js. We avoided bloated JavaScript frameworks like React to maintain a lightweight footprint compatible with standard university environments. As seen on screen, the Dashboard provides facility managers with instant situational awareness: total cumulative consumption, annual comparisons, and interactive time-series charts. The Energy Data view allows operators to inspect, filter, and manage monthly records seamlessly, with asynchronous AJAX communication providing smooth interactions without full page reloads."*

---

## Slide 7: Testing Strategy & Methodology

### Slide Content
* **Comprehensive Multi-Tier Testing Matrix:**
  * **Tier 1: Unit & Domain Service Tests (PHP CLI):** Direct testing of database connections, service queries, CRUD mutations, and validation boundaries.
  * **Tier 2: Machine Learning & Preprocessing Tests (Python Pytest):** Verification of dataset integrity, feature engineering calculations, and monthly summation math.
  * **Tier 3: Database Integration Tests (Python & PHP):** Constraint verification, schema compliance, and seeder idempotency.
  * **Tier 4: HTTP API Endpoint Tests:** Automated REST response code verification (200, 201, 404, 422), JSON schema integrity, and duplicate prevention.
* **Testing Discipline:**
  * Automated regression testing after every milestone commit.
  * Zero reliance on manual-only checks; all assertions are verifiable via CLI commands.

### Test Automation Matrix
| Test Suite File | Engine | Scope | Number of Tests |
| :--- | :--- | :--- | :---: |
| `tests/test_backend.php` | PHP CLI / PDO | Backend Services, CRUD, Auth, Validation | **33 Tests** |
| `tests/test_backend_api.py` | Python Pytest | HTTP API Endpoints via Apache Web Server | **10 Tests** |
| `tests/test_database.py` | Python Pytest | MySQL Relational Schema & Seeder Data | **8 Tests** |
| `tests/test_monthly_aggregation.py` | Python Pytest | Math & Feature Engineering Logic | **7 Tests** |
| `tests/test_preprocessing.py` | Python Pytest | BDG2 Hourly Cleaning Pipeline | **8 Tests** |
| **Total Automated Tests** | — | **Full System Surface** | **66 Tests** |

### Presenter Notes / Speaking Script
> *"A hallmark of our project is our rigorous testing methodology. We did not wait until the final weeks to test our software; quality assurance was embedded from Week 1. We designed a dual-tier automated testing strategy: Python Pytest validates the mathematical correctness of our data pipeline and HTTP API responses, while a native PHP test suite exercises our database models, authentication routines, and CRUD services. In total, 66 automated tests verify our codebase against strict assertions, ensuring that every layer behaves predictably and securely."*

---

## Slide 8: Testing Results & Bug Fixing

### Slide Content
* **Empirical Test Results:**
  * **66 of 66 Tests Passing (100% Pass Rate, 0 Failures).**
  * Automated execution time: **< 5 seconds** across all test suites.
* **Key Bugs Identified & Successfully Resolved During Weeks 1–6:**
  1. *Duplicate Record Insertion Bug:* Initially, concurrent POST requests could insert identical year/month records. **Fix:** Implemented database-level composite unique constraint `(building_id, meter_id, year, month)` and service-level duplicate pre-checks.
  2. *PDO Type Consistency:* Numeric columns were initially retrieved as strings by PHP PDO. **Fix:** Configured `PDO::ATTR_EMULATE_PREPARES => false` and explicit type-casting in domain models to ensure exact float/integer representations.
  3. *Leap Year Hourly Summation:* 2016 contained 8,784 hours (leap year) versus 8,760 in 2017. **Fix:** Refined monthly aggregation boundaries using exact calendar timestamps rather than hardcoded 24-hour day multiples.
  4. *Input Sanitization & Boundary Handling:* Rejection of invalid calendar months ($<1$ or $>12$) and negative consumption values. **Fix:** Fluent validation rules enforcing strict positive bounds.

### Visual Suggestions
* Terminal output screenshot showing `pytest` passing 33 tests and `test_backend.php` passing 33 tests with green checkmarks.
* "Before vs. After" code snippet showing the duplicate constraint resolution.

### Presenter Notes / Speaking Script
> *"As shown on this slide, our automated testing suite achieved a 100% pass rate across all 66 tests. During development, this empirical test harness allowed us to identify and remediate several subtle bugs early. For instance, we resolved a critical calendar discrepancy where leap year hours in February 2016 initially disrupted monthly summation. We also eliminated potential data collisions by enforcing composite unique database constraints, and we hardened our PDO connection against type coercion issues. Because of this continuous testing, our mid-term codebase is stable and regression-free."*

---

## Slide 9: System Integration Status

### Slide Content
* **Current Integration Surface:**
  * **Frontend $\leftrightarrow$ Backend:** 100% Integrated. Bootstrap pages make asynchronous AJAX requests to `/backend/api/` and render live JSON responses.
  * **Backend $\leftrightarrow$ Database:** 100% Integrated. PHP PDO services execute parameterized transactions against MySQL InnoDB tables.
  * **Data Pipeline $\leftrightarrow$ Database:** 100% Integrated. Cleaned CSV datasets are seeded directly into MySQL with verifiable record counts.
* **Planned Subsystem Integration (Weeks 11–12):**
  * **Backend $\leftrightarrow$ Python ML Predictor:** PHP `PredictionService` will trigger the Python ML inference script via a secure subprocess CLI call, passing forecast parameters and capturing structured JSON predictions.

### Integration Flow Diagram
$$\begin{matrix}
\text{Browser UI} & \xrightarrow{\text{AJAX JSON}} & \text{PHP API} & \xrightarrow{\text{PDO SQL}} & \text{MySQL DB} \\
\text{[Active]} & & \text{[Active]} & & \text{[Active]} \\
\Downarrow & & \Downarrow & & \\
\text{Dashboard View} & \xleftarrow{\text{Rendered Chart}} & \text{Inference JSON} & \xleftarrow{\text{Subprocess CLI}} & \text{Python ML} \\
\text{[Active]} & & \text{[Week 12]} & & \text{[Weeks 9-11]}
\end{matrix}$$

### Presenter Notes / Speaking Script
> *"Looking at system integration, all completed components are fully interconnected. The frontend dashboard dynamically queries the backend REST endpoints, and the PHP backend communicates seamlessly with MySQL using secure PDO queries. Furthermore, our offline data pipeline feeds verified data directly into the database through automated seeders. The only remaining integration step—scheduled for Weeks 11 and 12—is the bridge connecting the PHP backend to the Python machine learning inference module via a standard subprocess call, for which the database tables and backend service contracts are already prepared."*

---

## Slide 10: Deployment Readiness

### Slide Content
* **Turnkey Local Stack (XAMPP Environment):**
  * **Web Server:** Apache 2.4.58.
  * **Database Server:** MariaDB 10.4.32 / MySQL 8.0+.
  * **Runtime:** PHP 8.2.12 with `pdo_mysql` enabled.
  * **Analytics Runtime:** Python 3.13 with Scikit-learn, Pandas, NumPy.
* **Portability & Zero Cloud Lock-In:**
  * No dependence on proprietary cloud services (AWS, GCP, Azure).
  * No complex Docker or Kubernetes requirements.
  * Runs entirely on a standard laptop or laboratory workstation.
* **Reproducible Setup Process:**
  * Single DDL migration script: [`database/schema/create_tables.sql`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/database/schema/create_tables.sql).
  * Automated data seeder: [`database/seeds/seed_database.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/database/seeds/seed_database.php).
  * Ready for live demonstration before the evaluation committee today.

### Visual Suggestions
* Checklist graphic confirming all four services (Apache, MySQL, PHP, Python) active with green status indicators.

### Presenter Notes / Speaking Script
> *"EnerVision is entirely deployment-ready for local evaluation. Calibrated specifically for academic review, the system runs locally on a standard XAMPP environment without requiring external cloud accounts or complex deployment tools. Any evaluator can clone the repository, run the database creation script, execute the seeder, and have the full application operational within minutes. The system is currently running live on our demonstration machine, ready for committee inspection today."*

---

## Slide 11: Achieved Milestones & Current Progress

### Slide Content
* **Completed Milestones (Weeks 1 to 6 — 100% On Schedule):**
  * **Week 1:** Acquired official BDG2 dataset, audited data quality, selected candidate building `Hog_office_Betsy`.
  * **Week 2:** Developed automated cleaning pipeline, verified zero missing/zero values, verified timestamp continuity.
  * **Week 3:** Executed monthly aggregation (24 months, 11.48 GWh), engineered ML cyclical features, generated trend reports.
  * **Week 4:** Provisioned MySQL database (`enervision`), defined InnoDB schemas, created seeders, verified via PHP & Python.
  * **Week 5:** Built PHP backend architecture (MVC, PDO, `EnergyDataService`, `UserService`, `AuthMiddleware`, 33 unit tests).
  * **Week 6:** Implemented Bootstrap 5 frontend UI, responsive layouts, Chart.js trend visualizations, and data views.

### Milestone Tracking Progress Bar
$$\mathbf{50\%\text{ of 14-Week Lifecycle Completed — Core Architecture Operational}}$$

| Milestone Period | Planned Scope | Actual Delivery Status |
| :--- | :--- | :---: |
| **Weeks 1–3 (Data Foundations)** | Dataset Acquisition, Cleaning, Aggregation | **Completed (100%)** |
| **Weeks 4–6 (Web Foundations)** | MySQL Database, PHP Backend, Frontend UI | **Completed (100%)** |
| **Weeks 7–8 (Data Management & Analytics)** | CSV Uploader, Interactive Filters | **In Progress (Active)** |
| **Weeks 9–12 (Machine Learning & Integration)** | Model Training, Evaluation, Subprocess Bridge | **Scheduled** |
| **Weeks 13–14 (Verification & Final Defense)** | End-to-End Audit, Report & Presentation | **Scheduled** |

### Presenter Notes / Speaking Script
> *"Looking at our overall graduation project timeline, we have completed the first six weeks exactly on schedule, representing approximately 50% of the total 14-week lifecycle. In the first half of the project, we established the hardest infrastructure foundations: data science preprocessing, relational database schemas, secure backend services, and interactive user interfaces. Every planned milestone for the first half of the semester has been delivered, documented, and empirically tested."*

---

## Slide 12: Remaining Work & Plan to Completion

### Slide Content
* **Structured Roadmap for Weeks 7 through 14:**
  * **Week 7 (Data Management UI):** CSV upload parsing handler, client-side validation modal, manual data entry workflow.
  * **Week 8 (Historical Dashboard Polish):** Enhanced Chart.js multi-year comparative views, search and pagination refinement.
  * **Week 9 (Initial ML Model):** Chronological train/test split (2016 Train $\rightarrow$ 2017 Test), Scikit-learn Linear Regression model training.
  * **Week 10 (Model Evaluation & Benchmarking):** Evaluation metrics computation ($\text{MAE}$, $\text{RMSE}$, $R^2$), secondary baseline comparison (Ridge / Random Forest Regressor), model serialization (`.joblib`).
  * **Week 11 (Python Predictor Module):** Standalone CLI inference service receiving input parameters and emitting JSON forecasts.
  * **Week 12 (Full System Integration):** PHP backend `PredictionService` integration with Python ML module, database persistence, and UI display.
  * **Week 13 (End-to-End Verification):** Full system testing, error handling checks, edge-case remediation.
  * **Week 14 (Final Documentation & Defense):** Comprehensive academic report, final presentation, user guide.

### Visual Suggestions
* Gantt chart or clean timeline visualization illustrating Weeks 7 to 14 leading up to the final graduation defense.

### Presenter Notes / Speaking Script
> *"Our plan to completion is structured and disciplined. Over the next two weeks, we will finalize the data management UI, including secure CSV uploads. In Weeks 9 and 10, we will train and evaluate our machine learning models using chronological train-test splits and standard regression metrics like MAE, RMSE, and R-squared. In Weeks 11 and 12, we will connect the Python predictor to the PHP backend. The final two weeks will be dedicated to rigorous end-to-end verification, thesis documentation, and final defense preparation. We are fully confident in delivering the complete system on time."*

---

## Slide 13: Summary & Defense Q&A

### Slide Content
* **Key Mid-Term Takeaways:**
  * **Authentic Data Foundation:** Peer-reviewed BDG2 dataset, single commercial building, zero data fabrication.
  * **Robust Architecture:** Three-layer monolith with clean separation of concerns, secure PHP PDO backend, and normalized MySQL storage.
  * **Verified Quality:** 66 automated tests passing with 100% success rate.
  * **Clear Path to Completion:** Well-defined 14-week milestones with ML forecasting scheduled for the second half.
* **Live System Demonstration Available:**
  * Running locally on Apache/MySQL (`http://localhost/enervision/`).
* **Open for Discussion & Questions:**
  * Thank you for your time, guidance, and feedback.

### Presenter Notes / Speaking Script
> *"In summary, EnerVision is on track, architecturally sound, and backed by verifiable empirical data. We have built an operational, secure, and thoroughly tested three-layer system that is ready for the integration of our machine learning forecasting engine. We invite the committee to inspect our live running prototype and welcome your questions, feedback, and guidance. Thank you."*

---

## Appendix: Quick Reference Defense Fact Sheet

For rapid answers during questioning by committee members:

| Question / Topic | Fact / Specific Answer |
| :--- | :--- |
| **Dataset Name & Source** | Building Data Genome Project 2 (BDG2), Miller et al., *Nature Scientific Data* (2020), NUS BUDS Lab. |
| **Building Selected** | `Hog_office_Betsy` — Commercial office building in `Hog` site. |
| **Floor Area & Timezone** | Gross Floor Area: $23,175.3\text{ m}^2$ ($249,457\text{ sqft}$), Timezone: `US/Central`. |
| **Meter Type & Unit** | Primary Electricity Meter, readings in Kilowatt-hours ($\text{kWh}$). |
| **Temporal Coverage** | 2 full calendar years: January 1, 2016 to December 31, 2017 ($17,544$ hourly observations). |
| **Total Cumulative Electricity** | $11,475,365.26\text{ kWh}$ across 24 monthly periods. |
| **Peak vs. Minimum Month** | Peak: July 2016 ($1,002,230\text{ kWh}$) • Minimum: December 2017 ($202,201\text{ kWh}$). |
| **Database Schema** | MySQL InnoDB (`users`, `energy_data`, `predictions`, `reports`). |
| **Security Standards** | BCrypt password hashing, session tokens, native PDO server-side prepared statements (`ATTR_EMULATE_PREPARES => false`). |
| **Testing Coverage** | 66 automated tests passing (33 PHP service tests + 33 Python Pytest tests, 100% pass rate). |
| **Upcoming ML Models** | Scikit-learn Linear Regression (baseline) compared against Ridge / Lasso / Random Forest regressor with chronological split (2016 train / 2017 test). |
