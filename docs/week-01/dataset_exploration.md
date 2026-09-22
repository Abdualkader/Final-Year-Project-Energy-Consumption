# Dataset Exploration & Candidate Building Analysis — Week 1
## System: EnerVision (Smart Web-Based Energy Consumption Prediction System)

> **Document:** `docs/week-01/dataset_exploration.md`  
> **Milestone:** Week 1 — Dataset Selection & Initial Exploration  
> **Outputs:** `data/exploration/`  

---

## 1. Dataset Structural Overview

The Building Data Genome Project 2 (BDG2) dataset was downloaded into `data/raw/` and parsed using Python (Pandas 3.0.6, NumPy 2.5.2). The dataset comprises two foundational files:

### 1.1 `metadata.csv` (Building Catalog)
- **File Size:** 272,024 bytes (272 KB)
- **Total Records:** 1,636 buildings
- **Total Columns:** 32 metadata attributes
- **Key Columns:**
  - `building_id`: Primary string identifier (`<Site>_<Usage>_<Name>`)
  - `site_id`: University/corporate site pseudonym (19 sites, e.g., `Hog`, `Robin`, `Panther`, `Fox`)
  - `primaryspaceusage`: Primary occupancy category (16 distinct categories)
  - `sub_primaryspaceusage`: Granular facility function (e.g., `Office`, `College Laboratory`, `Classroom`)
  - `sqm` / `sqft`: Gross floor area in square meters and square feet
  - `timezone`: Local time zone (e.g., `US/Central`, `US/Eastern`)
  - `electricity`, `chilledwater`, `hotwater`, `steam`, `gas`, `solar`, `water`, `irrigation`: Meter presence indicators (`Yes` / `NaN`)

### 1.2 `electricity.csv` (Meter Readings)
- **File Size:** 174,239,039 bytes (174.2 MB)
- **Total Rows (Observations):** 17,544 rows
- **Total Columns:** 1,579 columns (1 `timestamp` column + 1,578 building electricity meter streams)
- **Temporal Horizon:** Exactly 2 calendar years:
  - **Start Date:** `2016-01-01 00:00:00`
  - **End Date:** `2017-12-31 23:00:00`
  - **Interval Frequency:** Exactly 1 hour ($17,543$ consecutive 1-hour steps)
  - **Duplicate Timestamps:** 0

---

## 2. Identification of Electricity Meter Data (Task 4)

In accordance with Task 4 requirements, electricity meter parameters were identified directly from the raw data and authoritative documentation:

| Parameter | Discovered Specification | Verification Source |
| :--- | :--- | :--- |
| **Meter Type** | `electricity` | `metadata.csv` column `electricity == 'Yes'` & file `electricity.csv` |
| **Measurement Unit** | **Kilowatt-Hours (kWh)** | BDG2 publication (Miller et al., Nature Sci Data 2020) |
| **Timestamp Format** | `YYYY-MM-DD HH:MM:SS` | First column of `electricity.csv` (ISO-8601 compatible string) |
| **Temporal Granularity** | Hourly cumulative readings | $\Delta t = 1.0\text{ hour}$ across all rows |
| **Building Identifier** | Unique string key per column | Format: `<Site>_<primaryspaceusage>_<Name>` |
| **Meter Representation**| One distinct column per building | 1,578 whole-building primary electricity meters |

---

## 3. Building Space Usage Distribution

Exploration of `metadata.csv` revealed that non-residential facilities constitute the vast majority of the dataset:

```
Primary Space Usage Breakdown:
├── Education:                     617 buildings (37.7%)
├── Office:                        307 buildings (18.8%)
├── Entertainment/public assembly: 204 buildings (12.5%)
├── Lodging/residential:           168 buildings (10.3%)
├── Public services:               166 buildings (10.1%)
└── Healthcare / Storage / Other:  174 buildings (10.6%)
```

---

## 4. Candidate Building Evaluation (Task 5)

EnerVision requires selecting **ONE non-residential building** that possesses:
1. Continuous electricity readings over the full 2-year period.
2. Zero missing values ($0.0\%$ missing).
3. Zero negative readings ($0.0\%$ negative).
4. No prolonged zero-power outages ($< 0.1\%$ zero values).
5. A realistic non-residential operational profile (clear working hours and weekend reductions).

Out of 1,269 non-residential buildings evaluated, **103 buildings** met the strict zero-missing, zero-negative, continuous operation criteria.

### Top Candidate Buildings Ranking

| Rank | Building ID | Category | Sub-Category | Floor Area ($\text{m}^2$) | Missing % | Zero % | Mean kWh | Max kWh |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **1** | **`Hog_office_Betsy`** | **Office** | **Office** | **23,175.3** | **0.00%** | **0.00%** | **654.09** | **2,522.58** |
| 2 | `Hog_office_Gustavo` | Office | Office | 6,582.4 | 0.00% | 0.00% | 531.27 | 1,205.45 |
| 3 | `Robin_office_Antonina`| Office | Office | 6,099.7 | 0.00% | 0.00% | 416.18 | 686.70 |
| 4 | `Hog_office_Shawnna` | Office | Office | 27,312.6 | 0.00% | 0.00% | 414.03 | 988.35 |
| 5 | `Hog_office_Bill` | Office | Office | 13,375.5 | 0.00% | 0.00% | 290.85 | 595.90 |
| **6** | **`Hog_education_Casandra`** | **Education** | **College Laboratory** | **26,033.7** | **0.00%** | **0.00%** | **1,079.30** | **2,261.61** |
| 7 | `Robin_education_Leslie` | Education | College Laboratory | 12,977.0 | 0.00% | 0.00% | 886.15 | 1,544.50 |
| 8 | `Robin_education_Derick` | Education | College Laboratory | 13,965.0 | 0.00% | 0.00% | 528.67 | 961.50 |

---

## 5. Primary Candidate Profile: `Hog_office_Betsy`

Based on data evidence, **`Hog_office_Betsy`** is designated as the primary candidate building for EnerVision:

### Building Metadata
- **Building Identifier:** `Hog_office_Betsy`
- **Site Identifier:** `Hog`
- **Primary Space Usage:** `Office`
- **Sub-Primary Space Usage:** `Office Building`
- **Gross Floor Area:** $23,175.3\text{ m}^2$ ($249,457.0\text{ sqft}$)
- **Timezone:** `US/Central`
- **Active Electricity Observations:** 17,544 hourly measurements (100% complete)

### Consumption Statistics (`Hog_office_Betsy`)

| Metric | Empirical Value |
| :--- | :--- |
| **Total Observations** | 17,544 hours (24 months) |
| **Missing Values** | 0 ($0.0\%$) |
| **Zero Values** | 0 ($0.0\%$) |
| **Negative Values** | 0 ($0.0\%$) |
| **Minimum Hourly Demand** | $86.461\text{ kWh}$ |
| **25th Percentile ($Q_1$)** | $330.351\text{ kWh}$ |
| **Median ($Q_2$)** | $439.707\text{ kWh}$ |
| **Mean Hourly Demand** | $654.091\text{ kWh}$ |
| **75th Percentile ($Q_3$)** | $860.301\text{ kWh}$ |
| **Maximum Hourly Demand** | $2,522.584\text{ kWh}$ |
| **Standard Deviation** | $482.467\text{ kWh}$ |

### Operational Behavior & Visual Evidence
Inspection of the hourly profile (`data/exploration/candidate_building_consumption.png`) exhibits classic commercial office dynamics:
1. **Diurnal Cycles:** Sharp ramp-up in energy demand around 06:00–08:00 AM on weekdays corresponding to business hours, peak HVAC, and equipment usage.
2. **Evening Setback:** Substantial decrease after 18:00 PM to a steady baseload of ~100–250 kWh.
3. **Weekend Effect:** Saturdays and Sundays exhibit significantly suppressed energy consumption compared to Monday–Friday.
4. **Seasonal Fluctuations:** Increased energy demand during summer months (June–August) driven by mechanical chilling and cooling load.

These distinct temporal patterns provide ideal feature signals for the machine learning regression models scheduled in Weeks 9–10.
