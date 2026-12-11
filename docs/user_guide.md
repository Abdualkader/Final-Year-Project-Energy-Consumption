# EnerVision — User Operational Manual & Feature Guide

> **Document:** `docs/user_guide.md`  
> **System Name:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Target Building:** `Hog_office_Betsy` ($23,175\text{ m}^2$)  
> **Target Users:** Facility Energy Managers, Sustainability Engineers, Academic Reviewers  
> **Milestone:** Final Graduation Release (Week 14)  

---

## 1. Introduction & User Roles

EnerVision provides facility managers and energy analysts with an intuitive, web-based platform to monitor historical electricity consumption, detect abnormal demand spikes, and generate forward-looking monthly energy forecasts.

### System Roles & Permissions:
* **Administrator (`admin`):** Full privileges including user administration, historical data ingestion (CSV upload), machine learning prediction generation, and report publishing.
* **Energy Analyst (`user`):** Operational privileges to explore historical data, apply multi-criteria filters, run forecasts, inspect residual diagnostics, and export analytical reports.

---

## 2. Getting Started & Authentication

### 2.1 Logging In
1. Open your web browser and navigate to `http://127.0.0.1:8000/login.html`.
2. Enter your authorized email address and password:
   - **Administrator:** `admin@enervision.local` / `AdminPassword123!`
   - **Analyst:** `analyst@enervision.local` / `UserPassword123!`
3. Click **Sign In**.
4. Upon successful authentication, a secure HTTP-only session cookie is established, and you are automatically redirected to the **Executive Dashboard**.

```
┌────────────────────────────────────────────────────────┐
│                      EnerVision                        │
│         Smart Energy Consumption Prediction            │
├────────────────────────────────────────────────────────┤
│ Email Address:    [ admin@enervision.local           ] │
│ Password:         [ ••••••••••••••                   ] │
│                                                        │
│                   [  Sign In  ]                        │
└────────────────────────────────────────────────────────┘
```

---

## 3. Executive Dashboard Navigation

The Dashboard (`dashboard.html`) serves as the central operational hub:

```
┌───────────────────────────────────────────────────────────────────────────────┐
│ [EnerVision Logo]   Hog_office_Betsy (Commercial Office)    [Admin Badge] [▾] │
├───────────────────────────────────────────────────────────────────────────────┤
│ [📊 Dashboard]  [⚡ Energy Data]  [🔮 Predictions]  [📑 Reports]  [🚪 Sign Out] │
├───────────────────────────────────────────────────────────────────────────────┤
│  ┌────────────────┐ ┌────────────────┐ ┌────────────────┐ ┌────────────────┐  │
│  │ 24-Mo Total    │ │ Monthly Avg    │ │ Peak Demand    │ │ Active Forecast│  │
│  │ 11,475,365 kWh │ │ 478,140 kWh    │ │ 1,780.00 kW    │ │ 12 Months 2018 │  │
│  └────────────────┘ └────────────────┘ └────────────────┘ └────────────────┘  │
│                                                                               │
│  ┌─────────────────────────────────────────────────────────────────────────┐  │
│  │ HISTORICAL CONSUMPTION TREND (2016–2017)                       [Full API]│  │
│  │   Chart.js Line Chart with Dual-Axis Consumption (kWh) and Demand (kW)   │  │
│  └─────────────────────────────────────────────────────────────────────────┘  │
└───────────────────────────────────────────────────────────────────────────────┘
```

### Key Dashboard Components:
1. **Facility Context Banner:** Displays building name (`Hog_office_Betsy`), gross floor area ($23,175\text{ m}^2$), and primary meter type (`electricity`).
2. **Executive KPI Cards:**
   - **Total Cumulative Consumption:** Exact 24-month historical sum ($11,475,365.26\text{ kWh}$).
   - **Average Monthly Baseline:** $478,140.22\text{ kWh/month}$.
   - **Maximum Peak Demand:** $1,780.00\text{ kW}$ (recorded July 2017).
   - **Active Predictions:** Real-time count of stored future monthly estimates in MySQL.
3. **Interactive Time-Series Canvas:**
   - Interactive Chart.js graph rendering 24 continuous monthly data points.
   - Hover over any data point to inspect exact watt-hours and recorded peak demand kilowatts.

---

## 4. Historical Energy Data Management

Navigate to **Energy Data** (`energy-data.html`) to audit and query historical meter readings:

### 4.1 Multi-Criteria Filtering
Use the filter header to isolate specific operational periods:
* **Year Filter:** Filter by `All Years`, `2016`, or `2017`.
* **Month Filter:** Focus on specific seasonal periods (e.g. June–August summer cooling).
* **Reset Button:** Instantly restores the full 24-record chronological view.

### 4.2 Data Table Features
* View exact values for **Consumption (kWh)**, **Mean Load (kW)**, **Peak Demand (kW)**, **Base Minimum (kW)**, and **Hours Count**.
* Click column headers to sort ascending or descending.

### 4.3 Data Export
Click **Export CSV** at the top right of the table to download the filtered dataset for external verification or auditing.

---

## 5. Generating Machine Learning Predictions

Navigate to **Predictions** (`predictions.html`) to invoke the scientific forecasting engine:

```
┌───────────────────────────────────────────────────────────────────────────────┐
│ GENERATE FUTURE CONSUMPTION FORECAST                                          │
├───────────────────────────────────────────────────────────────────────────────┤
│ Target Facility:  [ Hog_office_Betsy (23,175 m²)                   ] (Locked) │
│ Target Meter:     [ Electricity Meter (kWh)                        ] (Locked) │
│ Forecast Year:    [ 2018                                           ] (Dropdown)│
│ Forecast Horizon: [ 12 Months (Full Annual Planning Cycle)         ] (Dropdown)│
│ Model Pipeline:   [ Harmonic Seasonal Linear Regression v2.0.0     ] (Verified)│
│                                                                               │
│                   [ 🔮 Generate 12-Month Forecast ]                           │
└───────────────────────────────────────────────────────────────────────────────┘
```

### 5.1 Forecast Generation Workflow:
1. Select the **Forecast Year** (Default: `2018`).
2. Select the **Forecast Horizon** ($1$ to $12$ months).
3. Click **Generate Forecast**.
4. The system validates inputs, invokes the Python inference engine via the secure subprocess bridge, and displays an animated progress spinner.
5. In less than 1 second, the newly generated predictions are atomically persisted in MySQL and visually rendered in the forecast canvas.

### 5.2 Interpreting Forecast Visualizations
* **Historical vs. Forecast Dual Curve:** Blue line illustrates historical 2017 actuals; dashed amber curve displays predicted 2018 demand.
* **Peak Demand Alert:** Highlights summer cooling surge months (July 2018 predicted at $902,075.73\text{ kWh}$).
* **Prediction History & Audit Modal:** Click **View Prediction History** to review previous model runs, timestamp metadata, and coefficient lineage.

---

## 6. CSV Data Ingestion (Administrator Capability)

Authorized administrators can ingest new verified monthly meter batches via `energy-data.html`:

1. Scroll to the **Data Ingestion** section.
2. Select a UTF-8 encoded `.csv` file conforming to the required schema:
   ```csv
   building_id,meter_id,year,month,consumption_kwh,mean_hourly_kwh,peak_demand_kwh,min_hourly_kwh,std_hourly_kwh,hours_count
   Hog_office_Betsy,electricity,2018,1,185000.00,248.65,510.00,120.00,85.20,744
   ```
3. Click **Upload & Validate**.
4. The backend verifies MIME type, checks row syntax, checks column headers, and ingests records inside an ACID database transaction. If any row is corrupt, the entire upload is safely rolled back.

---

## 7. Reports & Executive Briefing Generation

Navigate to **Reports** (`reports.html`):
1. Select the reporting date range.
2. Choose report type: `Monthly Consumption Summary` or `Prediction vs Actual Audit`.
3. Click **Generate Report**.
4. EnerVision compiles summary statistics, maximum and minimum consumption months, and cost projections based on configured kilowatt-hour tariffs.
5. Click **Print / Export PDF** to generate an executive-ready paper or PDF document.
