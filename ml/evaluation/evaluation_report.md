# EnerVision — ML Model Training & Initial Evaluation Report

**Generated:** 2026-10-18T21:44:59.565970+00:00  
**Building ID:** Hog_office_Betsy  
**Meter ID:** electricity  
**Model:** Linear Regression (Harmonic Seasonal) (v1.0.0)  

---

## 1. Executive Summary

This report documents the first working machine-learning model developed for **EnerVision** (Week 9). The model predicts monthly electricity consumption in **kWh** using a strictly chronological train/validation split with **zero data leakage**.

- **Training Period:** 2016-01-01 to 2016-12-01 (12 monthly observations, Year 2016)
- **Validation Period:** 2017-01-01 to 2017-12-01 (12 monthly observations, Year 2017)
- **Primary Model:** Linear Regression with harmonic seasonal encoding (`sin_month`, `cos_month`, `is_summer`)
- **Key Finding:** The harmonic Linear Regression model outperforms the simple Historical Mean baseline by **78.8%** in MAE and provides a slight edge (**16.2%** MAE reduction) over the domain-expert Seasonal Naive benchmark.

---

## 2. Validation Benchmark Comparison (Unseen Year 2017)

All models and baselines were evaluated on the exact same 12-month test period (2017-01-01 to 2017-12-01).

| Model | MAE (kWh) | RMSE (kWh) | R² Score | MAPE (%) | Mean Bias (kWh) | Max Error (kWh) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Linear Regression (Harmonic Seasonal)** | 49,534.19 | 66,387.00 | 0.9304 | 12.02% | -38,602.87 | 159,046.42 |
| **Seasonal Naive (t-12)** | 59,140.57 | 72,046.71 | 0.9180 | 13.15% | -38,602.87 | 155,662.65 |
| **Historical Mean Baseline** | 233,952.75 | 254,529.47 | -0.0235 | 67.59% | -38,602.87 | 413,806.50 |
| **Linear Regression (Overfit Trend)** | 325,033.82 | 328,794.45 | -0.7080 | 97.61% | 325,033.82 | 445,224.22 |

---

## 3. Detailed Model Parameters & Coefficients

- **Algorithm:** `sklearn.linear_model._base.LinearRegression`
- **Intercept:** `408,874.79` kWh
- **Fitted Coefficients:**
  - `sin_month`: `-95,921.32`
  - `cos_month`: `-207,314.68`
  - `is_summer`: `265,700.58`

### Generalization Gap (Train vs. Validation)

- **Training MAE:** 53,407.13 kWh (MAPE: 12.54%, R²: 0.9419)
- **Validation MAE:** 49,534.19 kWh (MAPE: 12.02%, R²: 0.9304)
- **Generalization Gap (MAE):** 3,872.94 kWh

---

## 4. Month-by-Month Validation Breakdown (2017)

| Date | Actual (kWh) | Predicted LR (kWh) | Error (kWh) | Abs Error (%) | Seasonal Naive (kWh) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| 2017-01 | 236,745.5 | 181,374.4 | 55,371.1 | 23.4% | 229,489.6 |
| 2017-02 | 222,550.1 | 222,147.2 | 402.9 | 0.2% | 243,688.0 |
| 2017-03 | 273,762.7 | 312,953.5 | -39,190.8 | 14.3% | 278,490.4 |
| 2017-04 | 384,980.0 | 429,461.9 | -44,481.9 | 11.6% | 327,026.3 |
| 2017-05 | 482,054.4 | 540,453.8 | -58,399.4 | 12.1% | 577,978.8 |
| 2017-06 | 722,843.6 | 881,890.1 | -159,046.4 | 22.0% | 878,506.3 |
| 2017-07 | 911,248.2 | 902,075.7 | 9,172.4 | 1.0% | 1,002,230.3 |
| 2017-08 | 850,631.2 | 861,303.0 | -10,671.8 | 1.2% | 915,902.6 |
| 2017-09 | 677,142.9 | 770,496.7 | -93,353.8 | 13.8% | 619,126.3 |
| 2017-10 | 303,663.1 | 388,287.7 | -84,624.7 | 27.9% | 359,497.8 |
| 2017-11 | 238,242.1 | 277,295.8 | -39,053.7 | 16.4% | 311,778.7 |
| 2017-12 | 202,201.6 | 201,560.1 | 641.5 | 0.3% | 225,584.7 |

---

## 5. Methodological Observations & Limitations

1. **Trend Extrapolation Vulnerability:**
   Attempting to fit a continuous linear time trend (`time_index`) on a single year of training data (12 points) leads to severe extrapolation collapse ($R^2 = -0.708$) when projected into future years. Restricting features to cyclical and seasonal indicators prevents trend distortion.

2. **Sample Size Constraint:**
   With only 24 total monthly observations in the verified BDG2 dataset, statistical significance of R² should be interpreted cautiously. These results serve as a verified academic baseline.

3. **Absence of Exogenous Weather Signals:**
   Summer cooling spikes are currently approximated using calendar indicators (`is_summer`). Integrating outdoor temperature or Cooling Degree Days (CDD) could further improve model fidelity in future iterations.

---
*EnerVision University Graduation Project — Week 9 Pipeline Output*
