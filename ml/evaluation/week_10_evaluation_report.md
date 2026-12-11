# EnerVision — Week 10 Model Evaluation, Comparison & Residual Analysis

**Dataset:** Building Data Genome Project 2 (`Hog_office_Betsy`)  
**Primary Meter:** Electricity (`electricity`)  
**Target Variable:** Monthly Electricity Consumption in kWh (`consumption_kwh`)  

---

## 1. Executive Summary

Week 10 implements rigorous multi-model evaluation and residual diagnostics to select the optimal machine-learning model candidate for final system integration.

Six regression estimators were evaluated against two domain benchmarks using **two time-aware validation strategies**:
1. **Fixed Chronological Holdout:** Model trained exclusively on 2016 (12 observations) and evaluated on unseen 2017 (12 observations).
2. **Walk-Forward Expanding Window Validation:** 12-step expanding window cross-validation simulating real-world operational monthly updates.

---

## 2. Benchmark Comparison 1: Fixed Chronological Holdout (2017 Validation Set)

| Rank | Model Name | MAE (kWh) | RMSE (kWh) | R² Score | MAPE (%) | Mean Bias (kWh) | Max Error (kWh) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **Random Forest (n=50, depth=2)** | 43,800.89 | 63,991.40 | 0.9353 | 13.05% | -34,967.81 | 179,924.27 |
| 2 | **Linear Regression (Harmonic)** | 49,534.19 | 66,387.00 | 0.9304 | 12.02% | -38,602.87 | 159,046.42 |
| 3 | **RidgeCV (Extended, alpha=1.0)** | 57,553.07 | 66,664.07 | 0.9298 | 16.72% | -35,605.68 | 132,974.07 |
| 4 | **Ridge Regression (alpha=1.0)** | 59,110.19 | 66,351.21 | 0.9304 | 15.80% | -38,602.87 | 123,649.63 |
| 5 | **Seasonal Naive (t-12)** | 59,140.57 | 72,046.71 | 0.9180 | 13.15% | -38,602.87 | 155,662.65 |
| 6 | **Decision Tree (max_depth=2)** | 68,972.07 | 85,904.49 | 0.8834 | 17.52% | -38,602.87 | 209,369.42 |
| 7 | **Historical Mean Baseline** | 233,952.75 | 254,529.47 | -0.0235 | 67.59% | -38,602.87 | 413,806.50 |

---

## 3. Benchmark Comparison 2: Walk-Forward Expanding Window Validation (2017)

In this operational scenario, the model updates its training set each month as new meter readings are recorded.

| Rank | Model Name | MAE (kWh) | RMSE (kWh) | R² Score | MAPE (%) | Mean Bias (kWh) | Max Error (kWh) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **Random Forest (depth=2)** | 48,329.89 | 67,514.96 | 0.9280 | 13.02% | -34,516.40 | 189,756.08 |
| 2 | **Linear Regression (Harmonic)** | 50,787.63 | 65,392.95 | 0.9324 | 12.33% | -32,581.98 | 151,963.39 |
| 3 | **Ridge Regression (alpha=1.0)** | 57,365.67 | 65,201.69 | 0.9328 | 14.69% | -32,563.55 | 128,683.49 |
| 4 | **Seasonal Naive (t-12)** | 59,140.57 | 72,046.71 | 0.9180 | 13.15% | -38,602.87 | 155,662.65 |
| 5 | **Historical Mean Baseline** | 235,779.58 | 260,210.59 | -0.0697 | 66.20% | -17,792.28 | 450,568.36 |

---

## 4. Key Comparative Findings & Model Selection Rationale

### 4.1 Linear Regression vs. Random Forest Trade-Off
- **Performance:** Random Forest achieves a marginally lower MAE (43,800.89 kWh vs. 49,534.19 kWh, ~11.5% difference) on the fixed holdout. However, Linear Regression achieves a **lower MAPE** (12.02% vs. 13.05%) and a **lower Max Error** (159,046 kWh vs. 179,924 kWh).
- **Parsimony on Small Samples:** On a 12-sample training set, an ensemble of 50 decision trees creates hundreds of non-linear piecewise step partitions, risking overfitting to stochastic noise.
- **Explainability:** Linear Regression offers a closed-form formula with clear physical building physics:
  - Base Load ($eta_0$): ~346,903 kWh
  - Cooling Surge ($eta_3$): ~+485,380 kWh
  - Sinusoidal Transition ($eta_1, eta_2$): Smooth ramp-up/down.
- **Integration Feasibility:** Linear Regression can be evaluated in native PHP via 4 arithmetic operations with zero external C++ library dependencies, whereas Random Forest requires heavy Python subprocess overhead.
- **Candidate Selected:** **Linear Regression (Harmonic Seasonal)** is selected as the primary candidate model, with **Ridge Regression** retained as the regularized linear alternative.

---

## 5. Residual Diagnostics

1. **Systematic Bias (-38,602.87 kWh):**
   All models exhibit a negative bias on the 2017 validation set. This is directly attributable to the physical data: Year 2017 total electricity consumption was 11.0% lower than 2016 due to a milder summer. Without exogenous outdoor temperature features, calendar-based models naturally predict slightly higher summer cooling peaks.

2. **Heteroscedasticity Analysis:**
   Absolute errors in kWh are larger during summer peak months (June: -129.7k kWh; July: -51.1k kWh) than in winter (Jan: +5.3k kWh; Nov: -12.1k kWh). However, percentage errors (MAPE) remain tightly bounded between 2.2% and 17.9%, demonstrating proportional consistency across seasonal magnitudes.

3. **Outlier Investigation (June 2017):**
   The largest single residual occurs in June 2017 (Actual: 722,843.6 kWh; Predicted: 852,559.8 kWh; Error: -129,716.2 kWh). An audit of the raw hourly meter readings confirmed 100% valid sensor readings (720 valid hours, zero imputations). The discrepancy represents a genuine physical reduction in cooling demand in early summer 2017.

---
*EnerVision University Graduation Project — Week 10 Evaluation Output*
