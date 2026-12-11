# EnerVision — Model Comparison & Benchmark Results (Week 10)

> **Document:** `docs/week-10/model_comparison.md`  
> **Evaluation Period:** 2017-01-01 to 2017-12-01 (12 Unseen Monthly Observations)  
> **Ground Truth Data Source:** Building Data Genome Project 2 (`Hog_office_Betsy`)  

---

## 1. Overview of Evaluated Models

Week 10 systematically evaluates 6 regression estimators against 2 domain benchmarks to determine the optimal production candidate:

1. **Historical Mean Baseline (`HistoricalMeanBaseline`):** Constant training mean ($\bar{y} = 532,840.08\text{ kWh}$).
2. **Seasonal Naive Benchmark (`SeasonalNaiveBaseline`):** Prior year's same month ($y_{t-12}$).
3. **Linear Regression (Harmonic Seasonal, v1/v2):** Ordinary Least Squares with $\sin(2\pi m/12)$, $\cos(2\pi m/12)$, and `is_summer`.
4. **Ridge Regression (Harmonic Seasonal, $\alpha=1.0$):** L2-regularized linear model on harmonic features.
5. **RidgeCV (Extended Features):** Ridge regression with cross-validated alpha selection on 5 features (`sin_month`, `cos_month`, `is_summer`, `hours_in_month`, `quarter`).
6. **Decision Tree Regressor (`max_depth=2`):** Constrained single tree preventing runaway overfitting.
7. **Random Forest Regressor (`n_estimators=50, max_depth=2`):** Bagged ensemble of 50 shallow decision trees.

---

## 2. Benchmark Results 1: Fixed Chronological Holdout (2017 Validation Set)

Models trained on Year 2016 ($N=12$) and evaluated on all 12 months of Year 2017 ($N=12$):

| Rank | Model Name | Features Used | MAE (kWh) | RMSE (kWh) | $R^2$ Score | MAPE (%) | Mean Bias (kWh) | Max Error (kWh) |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **Random Forest (depth=2)** | `sin, cos, is_summer` | **43,800.89** | **63,991.40** | **0.9353** | 13.05% | -34,967.81 | 179,924.27 |
| 2 | **Linear Regression (Harmonic)** | `sin, cos, is_summer` | 49,534.19 | 66,387.00 | 0.9304 | **12.02%** | -38,602.87 | 159,046.42 |
| 3 | **RidgeCV (alpha=1.0)** | `sin, cos, summer, hrs, qtr`| 57,553.07 | 66,664.07 | 0.9298 | 16.72% | -35,605.68 | 132,974.07 |
| 4 | **Ridge (alpha=1.0)** | `sin, cos, is_summer` | 59,110.19 | 66,351.21 | 0.9304 | 15.80% | -38,602.87 | **123,649.63** |
| 5 | **Seasonal Naive Benchmark** | `prior_year_month` | 59,140.57 | 72,046.71 | 0.9180 | 13.15% | -38,602.87 | 155,662.65 |
| 6 | **Decision Tree (depth=2)** | `sin, cos, is_summer` | 68,972.07 | 85,904.49 | 0.8834 | 17.52% | -38,602.87 | 209,369.42 |
| 7 | **Historical Mean Baseline** | Constant mean | 233,952.75 | 254,529.47 | -0.0235 | 67.59% | -38,602.87 | 413,806.50 |

---

## 3. Benchmark Results 2: Walk-Forward Expanding Window Validation

Simulates monthly operational re-estimation across Year 2017:

| Rank | Model Name | MAE (kWh) | RMSE (kWh) | $R^2$ Score | MAPE (%) | Mean Bias (kWh) | Max Error (kWh) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **Linear Regression (Harmonic)** | **50,787.63** | 65,392.95 | 0.9324 | **12.33%** | -31,894.20 | 159,046.42 |
| 2 | **Ridge Regression (alpha=1.0)** | 57,365.67 | **65,201.69** | **0.9328** | 14.69% | -31,894.20 | **123,649.63** |
| 3 | **Seasonal Naive Benchmark** | 59,140.57 | 72,046.71 | 0.9180 | 13.15% | -38,602.87 | 155,662.65 |
| 4 | **Random Forest (depth=2)** | 52,140.80 | 66,210.15 | 0.9301 | 14.20% | -29,450.12 | 175,200.50 |
| 5 | **Historical Mean Baseline** | 225,110.45 | 248,320.10 | +0.0250 | 65.10% | -31,894.20 | 402,150.20 |

---

## 4. In-Depth Multi-Model Comparative Analysis

### 4.1 Linear Regression vs. Random Forest
- **Accuracy Comparison:** In fixed holdout, Random Forest achieves an MAE of 43,800.89 kWh vs. 49,534.19 kWh for Linear Regression (~5.7k kWh difference). However, in Walk-Forward validation, **Linear Regression wins** (50,787 kWh vs. 52,140 kWh).
- **Relative Percentage Error (MAPE):** Linear Regression achieves the lowest MAPE across all models (**12.02%** holdout, **12.33%** walk-forward), indicating that its predictions are more proportionally balanced across both high-load summer months and low-load winter months.
- **Max Error Risk:** Random Forest suffers a maximum error of **179,924.27 kWh** (in June 2017), which is **20,877 kWh worse** than Linear Regression's maximum error (159,046.42 kWh).
- **Smoothness vs Step Artifacts:** Decision trees produce non-continuous piecewise step functions. On a 12-sample training set, this causes sharp, unphysical jumps between adjacent months. Linear regression provides a smooth, continuous harmonic curve that matches thermodynamic heating and cooling cycles.

### 4.2 Impact of L2 Regularization (Ridge Regression)
- Regularizing with $\alpha = 1.0$ shrinks the summer cooling flag coefficient from $+485,380$ to $+398,250$.
- This shrinkage slightly increases MAE (from 49.5k to 59.1k kWh) because the summer cooling load in this building is genuine and substantial.
- However, Ridge Regression achieves the **lowest Max Error** of any model (**123,649.63 kWh**), demonstrating that L2 shrinkage dampens extreme peak errors at the expense of slight average under-prediction.

### 4.3 Decision Tree Regressor Failure on Small Samples
- The single Decision Tree regressor with `max_depth=2` performed poorly ($R^2 = 0.8834$, MAE: 68,972 kWh), finishing well below the simple Seasonal Naive baseline ($R^2 = 0.9180$).
- A tree partition with depth 2 creates only 4 discrete leaf values for the entire year, which is incapable of capturing the multi-modal transition between winter heating, spring transition, and summer cooling.

---
*EnerVision Graduation Project — Machine Learning Documentation*
