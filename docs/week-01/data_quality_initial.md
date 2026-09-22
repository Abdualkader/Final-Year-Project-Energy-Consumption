# Initial Data Quality Analysis & Preprocessing Preparation — Week 1
## System: EnerVision (Smart Web-Based Energy Consumption Prediction System)

> **Document:** `docs/week-01/data_quality_initial.md`  
> **Milestone:** Week 1 — Dataset Selection & Initial Exploration  
> **Target:** Quality Assessment & Week 2 Preprocessing Roadmap  

---

## 1. Objectives of Initial Quality Audit

This document details the data quality audit conducted on the raw Building Data Genome Project 2 (BDG2) dataset in accordance with **Task 6 (Initial Data Quality Analysis)**. 

The purpose of this inspection is to diagnose irregularities, quantify missingness, and identify anomalies across candidate buildings without altering the raw dataset. All data cleansing, filtering, and imputation procedures will take place in **Week 2**.

---

## 2. Global Quality Metrics Across All BDG2 Electricity Meters

An audit was performed across all **1,578 building electricity meter columns** in `data/raw/electricity.csv`:

```
Metric Audit across 1,578 Electricity Meters:
├── Total Observations per Meter: 17,544 rows (24 continuous months)
├── Duplicate Timestamps:         0 (0.00%)
├── Timestamp Continuity:         17,543 / 17,543 consecutive 1-hour steps (100.0%)
├── Total Missing Values across Meters: Variable (0.0% to 100.0%)
├── Negative Values across Dataset: None found (< 0.0 kWh is 0)
└── Meters with 0.0% Missing & 0.0% Zero Readings: 103 non-residential buildings
```

### 2.1 Missing Values Distribution
As illustrated in `data/exploration/data_quality_distribution.png`:
- While a subset of meters suffers from high missing rates (e.g., meters commissioned late in 2016 or discontinued in 2017), **over 700 meters have < 1% missing values**.
- Specifically, **103 non-residential buildings** contain complete records ($0$ missing values out of $17,544$ hourly points).

### 2.2 Timestamp Consistency & Regularity
- The date column strictly conforms to the `YYYY-MM-DD HH:MM:SS` format.
- Exactly 8,784 hours exist in 2016 (accounting for the February 29 leap day).
- Exactly 8,760 hours exist in 2017.
- There are no gaps in the timestamp index across the entire dataset.

---

## 3. Data Quality Findings for Primary Candidate: `Hog_office_Betsy`

| Check Item | Result | Assessment | Notes |
| :--- | :---: | :---: | :--- |
| **Missing Values** | `0` | **PERFECT** | No null, NaN, or blank fields |
| **Duplicate Timestamps** | `0` | **PERFECT** | Unique timestamp sequence |
| **Missing Timestamps** | `0` | **PERFECT** | Full 17,544 continuous hours |
| **Negative Energy Values** | `0` | **PERFECT** | No reverse power or sensor calibration errors |
| **Zero Values** | `0` | **PERFECT** | Continuous active load; no prolonged power failures |
| **Extreme Outliers** | `17` | **ACCEPTABLE** | Max reading is $2,522.6\text{ kWh}$ (~5.2× median); realistic summer chiller load spike |
| **Minimum Reading** | $86.46\text{ kWh}$ | **REALISTIC** | Base load during nighttime/unoccupied hours |
| **Mean vs. Median Ratio** | $1.48$ | **HEALTHY** | Positive skewness reflecting daytime business operation |

---

## 4. Quality Findings for Secondary Candidate: `Hog_education_Casandra`

| Check Item | Result | Assessment | Notes |
| :--- | :---: | :---: | :--- |
| **Missing Values** | `0` | **PERFECT** | Zero missing readings |
| **Duplicate Timestamps** | `0` | **PERFECT** | Exactly 17,544 hourly points |
| **Negative Energy Values** | `0` | **PERFECT** | Zero negative readings |
| **Zero Values** | `0` | **PERFECT** | Continuous active load |
| **Minimum Reading** | $320.36\text{ kWh}$ | **REALISTIC** | Higher baseline load due to 24/7 college laboratory equipment |
| **Mean Demand** | $1,079.30\text{ kWh}$| **STABLE** | Consistent academic facility consumption |

---

## 5. Identified Challenges & Week 2 Preprocessing Preparation

Although the candidate building (`Hog_office_Betsy`) exhibits 100% observational completeness, several key preprocessing steps are required for **Week 2**:

1. **Extraction of Isolated Building Dataset:**
   - The raw 174 MB file contains 1,578 building columns. Week 2 must extract only the selected building (`Hog_office_Betsy`), its meter type, and timestamps into a clean, standalone working file.
2. **Outlier Detection & Boundary Treatment:**
   - Analyze upper-tail load spikes ($> 2,000\text{ kWh}$) using statistical fences ($IQR$ and Z-score methods) to verify whether they represent legitimate summer peak cooling or anomalous spikes.
3. **Date/Time Decomposition & Feature Extraction Preparation:**
   - Extract calendar features (`year`, `month`, `day`, `hour`, `day_of_week`, `is_weekend`) necessary for temporal trend analysis.
4. **Data Type Casting & Integrity Checks:**
   - Ensure explicit type casting (IEEE 64-bit float for energy consumption, integer for calendar components).
5. **Storage of Processed Artifacts:**
   - Structure output in `data/processed/` ready for the monthly aggregation phase scheduled for Week 3.
