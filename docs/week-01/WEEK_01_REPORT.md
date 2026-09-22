# EnerVision — Week 1 Summary Report
## Dataset Selection and Initial Exploration

> **Project:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Milestone:** Week 1 of 14  
> **Date:** September 2026  
> **Status:** Completed  

---

## 1. Overview & Objective

The objective of **Week 1** was to:
1. Set up a clean data workspace.
2. Acquire the official **Building Data Genome Project 2 (BDG2)** dataset without data fabrication.
3. Explore the structure, columns, and meter types using Python (Pandas/NumPy).
4. Identify electricity meter data and evaluate candidate non-residential buildings.
5. Perform an initial data-quality audit to prepare for data cleaning in Week 2.

---

## 2. Dataset Selected

* **Dataset:** Building Data Genome Project 2 (BDG2)
* **Source:** Building and Urban Data Science (BUDS) Lab, National University of Singapore
* **Publication:** *Nature Scientific Data* (Miller et al., 2020)
* **Why it fits EnerVision:**
  * Contains real-world non-residential building energy meters (offices, university campuses).
  * Provides two full calendar years (2016 and 2017) at continuous hourly frequency.
  * Allows monthly aggregation ideal for classical machine learning prediction.
  * Preserves academic integrity (publicly available, peer-reviewed, reproducible).

---

## 3. Key Dataset Numbers

| Metric | Value |
| :--- | :--- |
| **Total Buildings in Metadata** | 1,636 buildings across 19 sites |
| **Buildings with Electricity Meters** | 1,578 buildings (96.5% of dataset) |
| **Primary Building Types** | Education (617), Office (307), Public Assembly (204), Services (166) |
| **Total Hourly Observations** | 17,544 rows per meter (2 full years) |
| **Date Range** | January 1, 2016 00:00 to December 31, 2017 23:00 |
| **Measurement Unit** | Kilowatt-hours (kWh) |
| **Timestamp Continuity** | 100% regular 1-hour intervals (0 missing time steps, 0 duplicates) |

---

## 4. Candidate Building Selected

EnerVision focuses on **one single non-residential building**. After screening 1,269 non-residential buildings, 103 buildings had 0% missing and 0% zero values. 

The top candidate selected for the project is:

### **`Hog_office_Betsy`**
* **Type:** Commercial Office Building
* **Site:** `Hog`
* **Gross Floor Area:** $23,175.3\text{ m}^2$ ($249,457\text{ sqft}$)
* **Timezone:** `US/Central`
* **Total Readings:** 17,544 continuous hourly measurements
* **Missing Values:** $0$ ($0.0\%$)
* **Zero Readings:** $0$ ($0.0\%$)
* **Negative Readings:** $0$ ($0.0\%$)
* **Average Demand:** $654.09\text{ kWh}$
* **Minimum Demand:** $86.46\text{ kWh}$ (nighttime baseload)
* **Maximum Demand:** $2,522.58\text{ kWh}$ (summer peak cooling load)
* **Why this building:** Clear daytime commercial office schedule (peak demand 07:00–18:00 on weekdays, sharp drop on weekends, higher load in summer for air conditioning). These strong seasonal and weekly patterns make it ideal for machine learning.

*(Secondary benchmark candidate available: `Hog_education_Casandra` - University Laboratory, Mean: $1,079.30\text{ kWh}$).*

---

## 5. Data Quality Audit Findings

* **Duplicates:** No duplicate timestamps found.
* **Missingness:** High quality across candidate subset (103 buildings with zero missing values).
* **Negatives:** No negative electricity readings found in the dataset.
* **Zero Values:** No sensor dropouts or long power outages detected for the selected candidate.
* **Observations:** High summer peaks will be evaluated with outlier detection in Week 2.

---

## 6. Deliverables & Files Created

### Raw Data (Immutable)
* `data/raw/metadata.csv` — Building catalog (272 KB)
* `data/raw/electricity.csv` — Hourly meter readings (174 MB, 17,544 rows $\times$ 1,579 cols)

### Exploration Outputs (`data/exploration/`)
* `dataset_overview.json` — High-level dataset summary
* `meter_types.csv` — Building count per meter type
* `time_coverage.json` — Timestamp verification and date boundaries
* `candidate_buildings.csv` — Ranked list of 103 high-quality candidate buildings
* `missing_values_summary.csv` — Missingness percentage across all 1,578 meters
* `consumption_statistics.csv` — Detailed statistical moments for top candidate
* `candidate_building_consumption.png` — 2-year electricity consumption plot with 14-day diurnal zoom
* `candidate_comparison_plot.png` — Comparative chart: Office vs. Education candidates
* `data_quality_distribution.png` — Histograms of missing values and zero readings

### Documentation (`docs/week-01/`)
* `dataset_selection.md` — Formal academic dataset justification
* `dataset_exploration.md` — In-depth exploratory analysis and candidate profile
* `data_quality_initial.md` — Quality inspection report and preprocessing preparation
* `WEEK_01_REPORT.md` — This summary report

### Python Scripts (`scripts/`)
* `download_bdg2.py` — Clean dataset acquisition script
* `explore_metadata.py` — Metadata analysis
* `explore_electricity.py` — Time-series and dimension exploration
* `analyze_candidate_buildings.py` — Quality scoring and ranking of candidate buildings
* `generate_plots.py` — Automated visualization generator

---

## 7. Next Step (Week 2 Preview)

**Week 2 Focus:** Dataset Cleaning and Preprocessing:
* Extract the isolated working dataset for `Hog_office_Betsy`.
* Perform statistical outlier detection and boundary checks.
* Decompose timestamps into calendar features (`year`, `month`, `day`, `hour`, `day_of_week`).
* Save the cleaned hourly dataset into `data/processed/` ready for monthly aggregation in Week 3.
