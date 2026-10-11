# EnerVision — Week 2 Summary Report

## Dataset Cleaning and Preprocessing

> **Project:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Milestone:** Week 2 of 14  
> **Date:** September 2026  
> **Status:** Completed & Validated

---

## 1. Overview & Objective

The objective of **Week 2** was to:

1. Build a reusable data preprocessing pipeline in Python (`ml/preprocessing/`).
2. Isolate and clean the electricity meter data for the selected building (**`Hog_office_Betsy`**).
3. Audit and handle missing values, duplicates, and invalid readings.
4. Perform an in-depth statistical outlier investigation (IQR fences).
5. Decompose timestamps into calendar features for time-series forecasting.
6. Export the clean dataset to `data/processed/selected_building_electricity_clean.csv`.
7. Verify all cleaning operations using an automated test suite (`tests/test_preprocessing.py`).

---

## 2. Cleaning Methods & Decisions

| Data Aspect                | Cleaning Strategy                                          | Decision / Action                                                                                                                                                                                          |
| :------------------------- | :--------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Building Isolation**     | Extracted single target building                           | Extracted `Hog_office_Betsy` from raw 1,578-column dataset into a lightweight working format.                                                                                                              |
| **Timestamp Parsing**      | Converted to ISO-8601 Datetime                             | Verified strict chronological order from `2016-01-01 00:00:00` to `2017-12-31 23:00:00`.                                                                                                                   |
| **Duplicates**             | Checked duplicate timestamps & rows                        | 0 duplicates found. All 17,544 rows retained.                                                                                                                                                              |
| **Missing Values**         | Checked for nulls / NaNs                                   | 0 missing values found. Linear interpolation fallback configured for pipeline safety.                                                                                                                      |
| **Negative Values**        | Enforced physical non-negativity ($\ge 0$)                 | 0 negative readings found in raw data. Lower bound enforced.                                                                                                                                               |
| **Zero Readings**          | Checked for continuous sensor dropout                      | 0 zero readings found. Building operates continuously with a minimum baseload of $86.46\text{ kWh}$.                                                                                                       |
| **Outliers & Peak Demand** | Statistical fences ($1.5 \times IQR$ and $3.0 \times IQR$) | Analyzed 996 values $> 1.5 \times IQR$. Confirmed they occur during hot summer afternoons (June–September, 12:00–18:00) due to central HVAC/chiller cooling. **Preserved legitimate seasonal peak loads.** |
| **Feature Engineering**    | Decomposed timestamps                                      | Added `year`, `month`, `day`, `hour`, `day_of_week`, `day_name`, `is_weekend`, `quarter`.                                                                                                                  |

---

## 3. Data Quality Comparison (Before vs. After)

| Metric                      | Raw Dataset (`data/raw/`)                  | Cleaned Dataset (`data/processed/`) |
| :-------------------------- | :----------------------------------------- | :---------------------------------- |
| **Target Building**         | `Hog_office_Betsy` (among 1,578 buildings) | `Hog_office_Betsy` (isolated)       |
| **Total Rows**              | 17,544 rows                                | 17,544 rows (100% retained)         |
| **Total Columns**           | 1,579 columns                              | 12 standardized columns             |
| **File Size**               | 174.2 MB                                   | 1.49 MB                             |
| **Missing Values**          | 0 ($0.0\%$)                                | 0 ($0.0\%$)                         |
| **Duplicate Timestamps**    | 0 ($0.0\%$)                                | 0 ($0.0\%$)                         |
| **Regular Hourly Interval** | 17,543 / 17,543 (100%)                     | 17,543 / 17,543 (100%)              |
| **Minimum Demand**          | $86.461\text{ kWh}$                        | $86.461\text{ kWh}$                 |
| **Mean Demand**             | $654.091\text{ kWh}$                       | $654.091\text{ kWh}$                |
| **Maximum Demand**          | $2,522.584\text{ kWh}$                     | $2,522.584\text{ kWh}$              |

---

## 4. Deliverables & Files Created

### Preprocessing Pipeline (`ml/preprocessing/`)

- [`ml/preprocessing/__init__.py`] — Package initializer
- [`ml/preprocessing/preprocess_electricity.py`] — Complete preprocessing pipeline class and CLI entrypoint

### Processed Output (`data/processed/`)

- [`data/processed/selected_building_electricity_clean.csv`] — 17,544 clean hourly records with 12 features (1.49 MB)
- [`data/processed/preprocessing_audit.json`] — Structured metadata audit log

### Automated Test Suite (`tests/`)

- [`tests/test_preprocessing.py`] — 8 automated pytest verification tests (**8 passed in 2.81s**)

### Documentation (`docs/week-02/`)

- [`docs/week-02/data_preprocessing.md`] — Comprehensive technical report and audit
- [`docs/week-02/WEEK_02_REPORT.md`] — Executive summary report

---

## 5. Testing Results

All 8 tests in `tests/test_preprocessing.py` passed with 100% success:

- `test_clean_file_exists`: Output file created and non-empty.
- `test_row_and_column_counts`: Verified 17,544 rows and 12 columns.
- `test_building_and_meter_identity`: Building is `Hog_office_Betsy`, meter is `electricity`.
- `test_no_null_values`: 0 null/NaN values.
- `test_no_duplicate_timestamps`: 0 duplicate timestamps.
- `test_chronological_ordering`: Strictly monotonic sequence, 1-hour interval regularity.
- `test_consumption_values_validity`: All numeric, non-negative, valid base load $> 50\text{ kWh}$.
- `test_calendar_features_integrity`: Calendar features perfectly match timestamp derivations.

---

## 6. Next Step (Week 3 Preview)

**Week 3 Focus:** Monthly Aggregation and Exploratory Analysis:

- Aggregate the 17,544 clean hourly records into monthly cumulative electricity consumption ($\text{kWh}$).
- Compute monthly summary metrics (total kWh, average power, peak demand).
- Generate initial monthly consumption trend charts and exploratory time-series plots.
- Save the monthly aggregated dataset ready for database seeding and machine learning.
