# EnerVision — Week 3 Summary Report
## Monthly Energy Aggregation and Exploratory Data Analysis

> **Project:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Milestone:** Week 3 of 14  
> **Date:** October 2026  
> **Status:** Completed & Empirically Verified  

---

## 1. Overview & Objective

The objective of **Week 3** was to:
1. Load the cleaned hourly electricity dataset for **`Hog_office_Betsy`** produced in Week 2.
2. Aggregate the $17,544$ hourly observations into a **monthly cumulative energy consumption dataset** based on physical meter semantics.
3. Validate temporal continuity, missingness, and range boundaries across all 24 monthly periods.
4. Conduct Exploratory Data Analysis (EDA) on monthly trends, peak demand, and seasonal cycles.
5. Engineer machine-learning features (`time_index`, cyclical `sin_month`, `cos_month`, `is_summer`, `quarter`).
6. Export the final datasets to `data/processed/` and produce publication-ready analytical charts in `data/exploration/`.
7. Verify all results with automated pytest tests (`tests/test_monthly_aggregation.py`).

---

## 2. Aggregation Method

* **Physical Unit & Semantics:** In BDG2, hourly readings represent energy consumed in kilowatt-hours ($\text{kWh}$). Over a 1-hour interval, energy ($\text{kWh}$) equals average power ($\text{kW}$).
* **Cumulative Monthly Formula:** The monthly electricity consumption is the exact mathematical sum of all hourly readings within each calendar month:
  $$\text{Monthly Consumption (kWh)} = \sum_{h=1}^{H_{\text{month}}} \text{Hourly\_kWh}_h$$
* **Total Hours Accounted:** 17,544 hours ($8,784\text{ hours}$ in 2016 leap year + $8,760\text{ hours}$ in 2017).

---

## 3. Final Monthly Dataset Highlights

* **Total Records:** 24 continuous monthly records (12 months in 2016 + 12 months in 2017).
* **Date Range:** `2016-01-01` to `2017-12-31` (2 full calendar years).
* **Missing Months:** $0$.
* **Duplicate Months:** $0$.
* **Total 2-Year Electricity:** $\mathbf{11,475,365.263\text{ kWh}}$ ($11.48\text{ GWh}$).
* **Monthly Mean Demand:** $478,140.22\text{ kWh}$ (~$478\text{ MWh}$).
* **Minimum Monthly Demand:** $202,201.65\text{ kWh}$ (December 2017).
* **Maximum Monthly Demand:** $1,002,230.32\text{ kWh}$ (July 2016).
* **Peak Hourly Demand:** $2,522.58\text{ kW}$ (observed in July 2016 and September 2017).

---

## 4. Key EDA & Seasonal Insights

1. **Clear Bell-Shaped Annual Seasonality:** Energy consumption follows a predictable summer cooling cycle. Minimum demand occurs in winter (December/January at ~$200–240\text{ MWh}$), climbs through spring, peaks dramatically in July/August ($910–1,002\text{ MWh}$), and decreases in autumn.
2. **Summer Chiller Peak:** Summer months consume nearly $4.5\times$ the electricity of winter months due to mechanical chilling and cooling in the $23,175\text{ m}^2$ office facility.
3. **Year-Over-Year Repeatability:** The 2016 and 2017 curves mirror each other closely, confirming operational stability and high model predictability.
4. **Demand-Energy Correlation:** Peak electrical demand ($P_{\max}$) correlates strongly with monthly cumulative energy ($R^2 \approx 0.88$).

---

## 5. Deliverables & Files Created

### Pipeline Module (`ml/preprocessing/`)
* [`ml/preprocessing/aggregate_monthly.py`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/ml/preprocessing/aggregate_monthly.py) — End-to-end aggregation, feature engineering, and chart generation module.

### Processed Datasets (`data/processed/`)
* [`data/processed/monthly_energy_consumption.csv`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/data/processed/monthly_energy_consumption.csv) — 24 monthly records with 13 analytical metrics (date, kWh, mean, max, min, std, hours count).
* [`data/processed/monthly_ml_features.csv`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/data/processed/monthly_ml_features.csv) — ML-ready feature matrix (`time_index`, `year`, `month`, `quarter`, `is_summer`, `sin_month`, `cos_month`, `consumption_kwh`).
* [`data/processed/monthly_aggregation_audit.json`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/data/processed/monthly_aggregation_audit.json) — Statistical audit log.

### Analytical Charts (`data/exploration/`)
* [`data/exploration/monthly_consumption_trend.png`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/data/exploration/monthly_consumption_trend.png) — 24-month chronological time-series line chart with baseline and summer shading.
* [`data/exploration/monthly_seasonal_comparison.png`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/data/exploration/monthly_seasonal_comparison.png) — Side-by-side seasonal bar chart (2016 vs. 2017).
* [`data/exploration/monthly_consumption_breakdown.png`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/data/exploration/monthly_consumption_breakdown.png) — Scatter plot (Peak Demand vs. Energy) and Boxplot distribution.

### Documentation (`docs/week-03/`)
* [`docs/week-03/monthly_aggregation.md`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs/week-03/monthly_aggregation.md) — Comprehensive technical report and data dictionary.
* [`docs/week-03/WEEK_03_REPORT.md`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/docs/week-03/WEEK_03_REPORT.md) — Executive summary report.

### Automated Tests (`tests/`)
* [`tests/test_monthly_aggregation.py`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/tests/test_monthly_aggregation.py) — 7 automated pytest validation tests (15/15 total project tests passing).

---

## 6. Testing Results

All 7 test cases in `tests/test_monthly_aggregation.py` passed with 100% success:
* `test_monthly_record_count`: Confirmed exactly 24 records.
* `test_building_and_meter_identity`: Confirmed 100% `Hog_office_Betsy` and `electricity`.
* `test_chronological_ordering`: Confirmed monotonic sequence, $t = 1 \dots 24$.
* `test_no_duplicate_months`: Confirmed 0 duplicate year-month pairs.
* `test_consumption_numeric_and_positive`: Confirmed strictly positive values in realistic commercial office bounds.
* `test_hours_sum_matches_raw_dataset`: Confirmed exactly $17,544$ hours accounted for.
* `test_ml_features_structure`: Confirmed 9 ML features, harmonic trigonometric encodings $[-1, 1]$, and zero nulls.

---

## 7. Next Step (Week 4 Preview)

**Week 4 Focus:** Development Environment and MySQL Database:
* Set up local development environment (XAMPP / Apache / MySQL).
* Design and execute relational schema DDL (`users`, `energy_data`, `predictions`).
* Create SQL seed scripts to populate `energy_data` with the verified monthly dataset.
* Verify database connectivity and test queries using PHP PDO.
