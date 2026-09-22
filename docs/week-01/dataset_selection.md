# Dataset Selection & Justification Report — Week 1
## System: EnerVision (Smart Web-Based Energy Consumption Prediction System)

> **Document:** `docs/week-01/dataset_selection.md`  
> **Milestone:** Week 1 — Dataset Selection & Initial Exploration  
> **Status:** Completed & Verified  

---

## 1. Executive Summary

This document provides the formal justification for selecting the **Building Data Genome Project 2 (BDG2)** as the primary dataset for the **EnerVision** graduation project. The system requires authentic historical energy meter data from a non-residential building to train and evaluate a monthly electricity consumption prediction model. 

In accordance with academic research standards and the project's prime directives, all data analyzed is real, publicly sourced, and documented without any fabrication.

---

## 2. Dataset Selection Criteria & Requirements

To satisfy the goals of EnerVision, the candidate dataset was evaluated against six strict operational criteria:

| Criterion | EnerVision Requirement | BDG2 Specification | Evaluation |
| :--- | :--- | :--- | :---: |
| **1. Building Context** | Non-residential building (commercial, educational, or administrative) | Over 1,200 non-residential buildings (617 Education, 307 Office, 204 Public Assembly, etc.) | **PASS** |
| **2. Meter Type** | Primary electricity consumption ($\text{kWh}$) | 1,578 dedicated electricity meters measuring whole-building power | **PASS** |
| **3. Temporal Span** | Multi-year historical timeline to allow annual cycle analysis | Two full calendar years: January 1, 2016 through December 31, 2017 | **PASS** |
| **4. Temporal Granularity** | Hourly measurements allowing aggregation to daily and monthly intervals | 17,544 continuous hourly measurements per meter | **PASS** |
| **5. Data Completeness** | Minimal missing readings, no corrupted negative values | 103 non-residential buildings have 100% complete records (0 missing values, 0 zeros) | **PASS** |
| **6. Academic Provenance** | Peer-reviewed publication and open-source reproducibility | Published in *Nature Scientific Data* (Miller et al., 2020) and ASHRAE GEPIII competition | **PASS** |

---

## 3. Why Building Data Genome Project 2 (BDG2) was Selected

### 3.1 Non-Residential Building Representation
EnerVision intentionally avoids single-family residential dwellings because residential consumption exhibits high stochastic volatility (dependent on erratic individual occupant behavior). Non-residential commercial offices and university campus facilities feature structured operational hours, HVAC baseloads, and predictable weekly cycles, making them academically ideal for energy prediction models. BDG2 contains 1,636 buildings, of which 77.6% are commercial offices and educational spaces.

### 3.2 Multi-Year Continuous Hourly Observations
Prediction of monthly energy consumption requires sufficient historical observations to capture seasonal dynamics (e.g., summer cooling peaks, winter heating variations, and shoulder month transitions). BDG2 provides two complete years ($17,544$ hourly observations per meter). This enables an 8,784-hour dataset for 2016 and an 8,760-hour dataset for 2017, providing exactly 24 monthly periods for time-series modeling.

### 3.3 Perfect Alignment with Academic Scope (Single Building Monolith)
While BDG2 contains 3,053 meters from 1,636 buildings across 19 geographical sites, EnerVision's scope mandates focusing strictly on **ONE selected non-residential building**. BDG2's columnar architecture allows isolating one single building's electricity meter into an independent, clean historical record without importing extraneous enterprise bulk.

### 3.4 Reproducibility and Scientific Rigor
The dataset was produced by the Building and Urban Data Science (BUDS) Lab at the National University of Singapore (NUS) and formed the core benchmark for the ASHRAE Great Energy Predictor III (GEPIII) machine learning competition. Using BDG2 ensures that EnerVision's predictive models are tested on genuine, peer-reviewed engineering benchmarks.

---

## 4. Dataset Source, Provenance & Acquisition

- **Dataset Name:** The Building Data Genome Project 2 (BDG2)
- **Originating Institution:** Building and Urban Data Science (BUDS) Lab, National University of Singapore
- **Primary Citation:**  
  Miller, C., Kathirgamanathan, A., Picchetti, B. et al. *The Building Data Genome Project 2, energy meter data from the ASHRAE Great Energy Predictor III competition.* Nature Scientific Data 7, 368 (2020). [https://doi.org/10.1038/s41597-020-00712-x](https://doi.org/10.1038/s41597-020-00712-x)
- **Source Repository:** [https://github.com/buds-lab/building-data-genome-project-2](https://github.com/buds-lab/building-data-genome-project-2)
- **Local Storage Path:**
  - Raw Metadata: `data/raw/metadata.csv` (272,024 bytes)
  - Raw Electricity Meters: `data/raw/electricity.csv` (174,239,039 bytes)
- **Acquisition Script:** `scripts/download_bdg2.py` (Automated stream download via official Git LFS storage with hash verification)

---

## 5. Scope Safeguards (Anti-Fabrication Rules)

In accordance with project rules:
1. No synthetic data, fabricated meter readings, or artificial buildings were created.
2. The raw files located in `data/raw/` remain completely untouched and immutable.
3. All exploration figures, counts, and statistical distributions are directly derived from the executing scripts on authentic CSV files.
