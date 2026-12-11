# EnerVision — Graduation Project Demonstration & Defense Guide

> **Document:** `docs/graduation_demonstration_guide.md`  
> **System Name:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Audience:** Graduation Examination Committee, Academic Supervisors, Project Team  
> **Target Building:** `Hog_office_Betsy` ($23,175\text{ m}^2$ Commercial Office Facility)  
> **Milestone:** Final Graduation Release (Week 14)  

---

## 1. Pre-Demonstration Checklist (T-Minus 15 Minutes)

Complete this checklist on the presentation workstation before inviting the examination committee:

- [ ] **Hardware & Power:** Laptop connected to AC power and external display/projector.
- [ ] **Services Running:**
  - MySQL daemon active on port 3306 (`netstat -ano | findstr 3306`).
  - PHP development server active on `http://127.0.0.1:8000` (`task-214` or `php -S 127.0.0.1:8000`).
- [ ] **Database State:**
  - Verified 24 historical records in `energy_data`: `SELECT COUNT(*) FROM energy_data;` (returns 24).
  - Verified 2 user accounts in `users`: `SELECT COUNT(*) FROM users;` (returns 2).
- [ ] **Python Environment:**
  - Virtual environment verified: `python -c "import sklearn, joblib, pandas; print('OK')"`
  - Candidate model artifacts present in `ml/models/`.
- [ ] **Web Browser:**
  - Browser opened in clean/incognito window at `http://127.0.0.1:8000`.
  - Browser zoom set to 100% with DevTools ready if technical inspection is requested.
- [ ] **Terminal Window:**
  - Clean PowerShell/CMD terminal open at project root ready to run `pytest tests/ -v`.

---

## 2. The 8-Step Graduation Demonstration Script

### Step 1: Project Overview & Academic Problem Statement (Time: 2 Mins)
* **Action:** Stand by Title Slide or EnerVision Landing Page.
* **Talking Points:**
  - *"Honorable Committee Members: Commercial office facilities face massive volatility in electrical utility expenses due to severe summer cooling demands. Peak-demand tariff penalties can double an electricity bill if chiller loads are unmanaged."*
  - *"EnerVision is a smart, web-based energy consumption prediction system developed as a self-contained, reproducible Three-Layer Monolith. We selected building `Hog_office_Betsy`, a $23,175\text{ m}^2$ commercial office facility from the Building Data Genome Project 2 (BDG2). Over 24 continuous calendar months, this facility consumed $11.47\text{ million kWh}$ with a $5\times$ surge between January winter baseline ($181\text{k}\text{ kWh}$) and July peak air conditioning ($911\text{k}\text{ kWh}$)."*

---

### Step 2: System Architecture & Design Philosophy (Time: 1.5 Mins)
* **Action:** Briefly show `docs/system_architecture.md` diagram or verbalize the 3 layers.
* **Talking Points:**
  - *"Our system follows strict software engineering discipline: a clean Three-Layer Monolith."*
  - *"Layer 1: An accessible HTML5 / Bootstrap 5.3.3 and Chart.js 4.4 frontend.*"
  - *"Layer 2: A native PHP 8.2 application layer using prepared statements and object-oriented service architecture.*"
  - *"Layer 3: An optimized MySQL 8.0 InnoDB database paired with a dedicated Python 3 Scikit-learn machine learning module connected via a secure, sandboxed STDIN/STDOUT IPC pipe."*

---

### Step 3: Secure Authentication & Role-Based Access (Time: 1 Min)
* **Action:**
  1. Navigate to `http://127.0.0.1:8000/login.html`.
  2. Type invalid credentials to demonstrate input validation and user-safe error messaging.
  3. Enter: `admin@enervision.local` and `AdminPassword123!`.
  4. Click **Sign In**.
* **Talking Points:**
  - *"All passwords are cryptographically hashed using BCrypt with a cost factor of 10. Sessions are protected via HTTP-only, SameSite cookies with immediate ID regeneration upon login to eliminate session fixation risks."*

---

### Step 4: Executive Dashboard & Historical Analytics (Time: 2 Mins)
* **Action:**
  1. Showcase the 4 executive KPI cards on `dashboard.html`.
  2. Point out:
     - Total Historical Consumption: **$11,475,365.26\text{ kWh}$**
     - Monthly Average: **$478,140.22\text{ kWh}$**
     - Peak Demand: **$1,780.00\text{ kW}$**
  3. Hover mouse along the interactive Chart.js time-series curve.
* **Talking Points:**
  - *"Notice the 4 KPI metric cards. These are not static figures—they are computed via SQL aggregation over all 17,544 valid sensor hours from BDG2.*"
  - *"The dual-axis chart visualizes the dramatic seasonal cooling surge: during June, July, and August, demand climbs from baseline levels to nearly $1\text{ million kWh}$ per month."*

---

### Step 5: Historical Data Exploration & Multi-Criteria Filtering (Time: 1.5 Mins)
* **Action:**
  1. Click **Energy Data** in the navigation bar (`energy-data.html`).
  2. Filter by Year: Select `2016` (table updates to 12 rows).
  3. Filter by Year: Select `2017` (table updates to 12 rows).
  4. Click **Reset Filter** (table shows all 24 records).
  5. Click **Export CSV** to demonstrate instantaneous data export.
* **Talking Points:**
  - *"Facility analysts can inspect granular monthly data including mean hourly load, peak demand kW, and baseline standard deviation. The entire dataset reflects 100% completeness with zero missing records or synthetic fabrication."*

---

### Step 6: Machine Learning Prediction Generation (Time: 2.5 Mins)
* **Action:**
  1. Click **Predictions** (`predictions.html`).
  2. Select Forecast Year: `2018`.
  3. Select Forecast Horizon: `12 Months`.
  4. Click **Generate Forecast**.
  5. Watch the spinner execute in $< 1\text{ second}$.
  6. Inspect the resulting prediction chart comparing 2018 forecast against historical 2017.
* **Talking Points:**
  - *"When we click 'Generate Forecast', PHP securely passes parameters to Python via a sandboxed subprocess pipe. The scientific engine loads our verified Candidate Model v2—Harmonic Seasonal Linear Regression.*"
  - *"Notice the results: For January 2018, the model predicts $181,374\text{ kWh}$, accurately reflecting winter base load. For peak summer July 2018, it forecasts $902,075\text{ kWh}$—matching the historical 2017 peak ($911,248\text{ kWh}$) with an error of only $1.01\%$.*"
  - *"Clicking generate again demonstrates our idempotent upsert (`INSERT ... ON DUPLICATE KEY UPDATE`): existing records are seamlessly refreshed without duplicates or database errors."*

---

### Step 7: Prediction History Audit & Executive Reporting (Time: 1.5 Mins)
* **Action:**
  1. Click **View Prediction History** to show the audit modal with model version (`2.0.0`) and execution timestamps.
  2. Click **Reports** (`reports.html`).
  3. Click **Generate Report** to preview the executive summary.
  4. Click **Print / Export PDF** to trigger the browser's clean print preview.
* **Talking Points:**
  - *"EnerVision bridges technical engineering with executive decision-making. Management can instantly export audited, presentation-ready monthly summaries for budgeting and tariff review."*

---

### Step 8: Comprehensive Quality Assurance & Code Integrity (Time: 2 Mins)
* **Action:**
  1. Switch to the terminal window.
  2. Run the full automated test suite:
     ```bash
     pytest tests/ -v
     ```
  3. Highlight the 100% pass rate across all 151 Python tests.
  4. Run the PHP integration harness:
     ```bash
     php tests/test_prediction_integration.php
     ```
* **Talking Points:**
  - *"Finally, software quality: Our application is backed by 276 automated test assertions covering data validation, mathematical harmonics, database integrity, and security hardening."*
  - *"Every single test passes with 100% green status, proving that EnerVision is stable, secure, and ready for deployment."*

---

## 3. Examination Committee Q&A Preparation

### Question 1: "Why did you use Linear Regression instead of a Deep Learning model like LSTM or Transformer?"
* **Answer:**
  *"That was a deliberate engineering and scientific decision. In monthly energy modeling, we have 24 historical data points. Deep learning models like LSTMs have thousands to millions of parameters and require large datasets ($n > 10,000$) to avoid catastrophic overfitting and variance drift. Our Harmonic Seasonal Linear Regression model uses just 4 closed-form parameters ($\beta_0$, $\sin$, $\cos$, $\text{summer}$), achieves a high $R^2$ of $0.9304$ on holdout data, produces the lowest MAPE ($12.02\%$), is completely explainable to facility managers, and executes in under $2\text{ milliseconds}$."*

### Question 2: "How do you protect against Command Injection when PHP executes Python scripts?"
* **Answer:**
  *"We do not use unsafe shell functions like `exec()` or `system()` with concatenated command strings. Instead, our `PythonPredictionBridge` uses `proc_open` with strict argument vectors, bypassing the shell interpreter completely. Furthermore, data is passed through the standard input (STDIN) stream as a serialized JSON payload, and backend validation strictly rejects any non-integer year or month before the process is spawned."*

### Question 3: "Is the data real or did you generate it?"
* **Answer:**
  *"100% of the data is real empirical data from the Building Data Genome Project 2 (BDG2), published in Nature Scientific Data in 2020. Specifically, we used 17,544 continuous hourly electricity meter readings from building `Hog_office_Betsy`, a $23,175\text{ m}^2$ commercial office building. We applied zero synthetic imputation."*

### Question 4: "Why does the model have a slightly higher error in April and November?"
* **Answer:**
  *"In commercial office facilities, April and November are 'shoulder months'—transitional periods where weather fluctuates between heating and cooling mode depending on localized weather fronts. Because our model relies on calendar harmonics rather than real-time daily weather forecasts, shoulder-season transitions exhibit natural variance. However, for the critical peak cooling months where utility tariff penalties occur (June–August), our model's error drops to between $1.01\%$ and $5.29\%$."*

---

## 4. Contingency Recovery Plan (During Live Defense)

| Scenario | Immediate Fix |
| :--- | :--- |
| **Port 8000 in use or blocked** | Run on alternate port: `php -S 127.0.0.1:8080` and access `http://127.0.0.1:8080`. |
| **MySQL Service stops** | Open terminal and restart: `C:\xampp\mysql\bin\mysqld.exe --defaults-file=C:\xampp\mysql\bin\my.ini --console`. |
| **Accidental database modification** | Run reset seed: `mysql -u root enervision < database/schema.sql; mysql -u root enervision < database/seeds/seed_data.sql`. |
| **Network disconnection** | EnerVision runs 100% offline locally; no internet connection is required. |
