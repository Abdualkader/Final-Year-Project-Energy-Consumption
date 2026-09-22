# Dataset Preprocessing & Cleaning Report — Week 2
## System: EnerVision (Smart Web-Based Energy Consumption Prediction System)

> **Document:** `docs/week-02/data_preprocessing.md`  
> **Milestone:** Week 2 — Dataset Cleaning and Preprocessing  
> **Status:** Completed & Empirically Verified  

---

## 1. Executive Summary

This report documents the dataset cleaning and preprocessing phase conducted during **Week 2** for the **EnerVision** project. Building upon the exploration of Week 1, the pipeline extracts the primary commercial office building candidate (**`Hog_office_Betsy`**), audits data quality, handles edge-case anomalies, structures time-series calendar features, and exports a production-grade clean dataset into `data/processed/selected_building_electricity_clean.csv`.

All operations were executed via a reusable Python pipeline (`ml/preprocessing/preprocess_electricity.py`) and verified through an automated test suite (`tests/test_preprocessing.py`).

---

## 2. Preprocessing Pipeline Architecture

The preprocessing workflow follows a deterministic 8-step pipeline:

```
┌────────────────────────────────────────────────────────┐
│ 1. Load Raw BDG2 Dataset (data/raw/electricity.csv)    │
└───────────────────────────┬────────────────────────────┘
                            ▼
┌────────────────────────────────────────────────────────┐
│ 2. Extract Single Target Building ('Hog_office_Betsy') │
└───────────────────────────┬────────────────────────────┘
                            ▼
┌────────────────────────────────────────────────────────┐
│ 3. Parse ISO-8601 Timestamps & Sort Chronologically    │
└───────────────────────────┬────────────────────────────┘
                            ▼
┌────────────────────────────────────────────────────────┐
│ 4. Deduplication Audit (Verify 0 duplicate rows/times) │
└───────────────────────────┬────────────────────────────┘
                            ▼
┌────────────────────────────────────────────────────────┐
│ 5. Missing Value Audit & Imputation Guardrails         │
└───────────────────────────┬────────────────────────────┘
                            ▼
┌────────────────────────────────────────────────────────┐
│ 6. Energy Range & Outlier Validation (IQR Analysis)    │
└───────────────────────────┬────────────────────────────┘
                            ▼
┌────────────────────────────────────────────────────────┐
│ 7. Calendar Feature Engineering (12 Standard Columns)  │
└───────────────────────────┬────────────────────────────┘
                            ▼
┌────────────────────────────────────────────────────────┐
│ 8. Export Clean Dataset to data/processed/             │
└────────────────────────────────────────────────────────┘
```

---

## 3. Data Quality Comparison (Before vs. After Cleaning)

The table below contrasts the raw dataset against the resulting clean dataset:

| Dimension / Metric | Before Preprocessing (`data/raw/`) | After Preprocessing (`data/processed/`) | Status |
| :--- | :--- | :--- | :---: |
| **Dataset Scope** | 1,578 building meter columns (174 MB) | 1 isolated building: `Hog_office_Betsy` | **OPTIMIZED** |
| **Total Rows** | 17,544 rows | 17,544 rows | **PRESERVED** |
| **Total Columns** | 1,579 columns | 12 standardized columns | **STANDARDIZED** |
| **File Format & Size** | Uncompressed raw CSV ($174.2\text{ MB}$) | Structured clean CSV ($1.49\text{ MB}$) | **EFFICIENT** |
| **Missing Values ($NaN$)**| 0 ($0.00\%$) | 0 ($0.00\%$) | **VERIFIED** |
| **Duplicate Timestamps** | 0 ($0.00\%$) | 0 ($0.00\%$) | **VERIFIED** |
| **Timestamp Continuity** | 17,543 consecutive 1-hour steps | 17,543 consecutive 1-hour steps | **100% REGULAR** |
| **Negative Energy Readings**| 0 | 0 (Lower bound enforced $\ge 0$) | **PHYSICAL COMPLIANCE** |
| **Zero Power Outages** | 0 ($0.00\%$) | 0 ($0.00\%$) | **CONTINUOUS LOAD** |
| **Minimum Demand** | $86.461\text{ kWh}$ | $86.461\text{ kWh}$ | **REALISTIC BASELOAD** |
| **Maximum Demand** | $2,522.584\text{ kWh}$ | $2,522.584\text{ kWh}$ | **PRESERVED PEAK** |
| **Mean Demand** | $654.091\text{ kWh}$ | $654.091\text{ kWh}$ | **MAINTAINED** |
| **Median Demand** | $439.707\text{ kWh}$ | $439.707\text{ kWh}$ | **MAINTAINED** |

---

## 4. In-Depth Cleaning Decisions & Analysis

### 4.1 Missing Data Handling (Task 3 Decision)
* **Initial Audit:** The selected building (`Hog_office_Betsy`) contains **zero missing observations** out of $17,544$ hourly time steps.
* **Pipeline Remediation Strategy:** To ensure pipeline robustness for any future data imports, the module implements linear interpolation bounded to $\le 2$ consecutive hours (appropriate for continuous utility meters), with boundary backfilling and forward filling. Since no missing observations were present, no data alteration was required.

### 4.2 Deduplication Audit (Task 4 Decision)
* **Timestamp Duplicates:** Verified that all $17,544$ timestamps are unique.
* **Exact Row Duplicates:** Verified 0 duplicate rows exist.
* **Decision:** Retained all $17,544$ observations in their original sequence.

### 4.3 Invalid Values and Outlier Analysis (Task 5 Decision)
Statistical evaluation of the hourly consumption values yielded:
* **First Quartile ($Q_1$):** $330.351\text{ kWh}$
* **Third Quartile ($Q_3$):** $860.301\text{ kWh}$
* **Interquartile Range ($IQR$):** $529.950\text{ kWh}$
* **Upper Fence ($Q_3 + 1.5 \times IQR$):** $1,655.226\text{ kWh}$
* **Extreme Upper Fence ($Q_3 + 3.0 \times IQR$):** $2,450.151\text{ kWh}$

#### Outlier Investigation & Preservation Rationale:
* **Mild Outliers ($> 1.5 \times IQR$):** 996 observations ($5.68\%$).
* **Extreme Outliers ($> 3.0 \times IQR$):** 23 observations ($0.13\%$).
* **Temporal Distribution Analysis:**
  * Monthly: 92.5% of values above the $1.5 \times IQR$ fence occur strictly between **June and September** (July: 379, August: 286, September: 140, June: 152).
  * Diurnal: Peak occurrences concentrate heavily during **afternoon hours (12:00–18:00)**.
  * The maximum recorded values (~$2,522\text{ kWh}$) occurred on hot summer afternoons (July 11, 2016 at 16:00 and September 22, 2017 at 16:00).
* **Engineering Decision:** These values represent **legitimate seasonal cooling demand (chiller and central HVAC load)** in a large ($23,175\text{ m}^2$) commercial office facility in the US Central climate. Deleting or clipping these readings would distort actual summer peak demand and ruin monthly cumulative energy accuracy. Therefore, in accordance with Task 5 directives, all high-consumption values were preserved.

### 4.4 Date and Time Validation (Task 6 Decision)
* **Start Timestamp:** `2016-01-01 00:00:00`
* **End Timestamp:** `2017-12-31 23:00:00`
* **Time Span:** Exactly $731\text{ days}$ ($17,544\text{ hours}$):
  * Leap Year 2016: 366 days $\times$ 24 hours = 8,784 hours.
  * Standard Year 2017: 365 days $\times$ 24 hours = 8,760 hours.
* **Continuity:** Verified that every consecutive row advances by exactly $1.0\text{ hour}$ ($\Delta t = 1\text{ hr}$). No temporal gaps exist.

---

## 5. Final Dataset Structure (`selected_building_electricity_clean.csv`)

The preprocessed dataset is structured into 12 standardized columns:

| Column Name | Data Type | Description | Sample Value |
| :--- | :--- | :--- | :--- |
| `timestamp` | `VARCHAR(19)` | Formatted ISO timestamp string | `2016-01-01 00:00:00` |
| `building_id` | `VARCHAR(100)` | Unique building identifier | `Hog_office_Betsy` |
| `meter_id` | `VARCHAR(50)` | Primary utility meter type | `electricity` |
| `consumption_kwh`| `DECIMAL(12,3)` | Measured hourly electricity demand | `241.827` |
| `year` | `SMALLINT` | Four-digit calendar year | `2016` |
| `month` | `TINYINT` | Calendar month (1–12) | `1` |
| `day` | `TINYINT` | Day of month (1–31) | `1` |
| `hour` | `TINYINT` | Hour of day (0–23) | `0` |
| `day_of_week` | `TINYINT` | Day index (0 = Monday, 6 = Sunday) | `4` |
| `day_name` | `VARCHAR(15)` | English day name string | `Friday` |
| `is_weekend` | `TINYINT` | Binary indicator (1 if Sat/Sun, else 0)| `0` |
| `quarter` | `TINYINT` | Calendar quarter (1–4) | `1` |

---

## 6. Verification and Test Results

All functionality was verified through automated tests (`tests/test_preprocessing.py`):
* **File Existence & Integrity:** Confirmed `data/processed/selected_building_electricity_clean.csv` is non-empty ($1.49\text{ MB}$).
* **Dimensional Correctness:** Confirmed exactly 17,544 rows and 12 columns.
* **Completeness:** Confirmed 0 nulls across all cells.
* **Temporal Consistency:** Confirmed monotonic chronological ordering and 1-hour interval regularity.
* **Value Validity:** Confirmed numeric types, non-negativity, and realistic base load boundaries ($> 50\text{ kWh}$).
* **Test Status:** **8 passed in 2.81 seconds** (100% test pass rate).
