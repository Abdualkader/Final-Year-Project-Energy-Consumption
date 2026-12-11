# EnerVision — Model Training Pipeline & Artifact Registry (Week 9)

> **Document:** `docs/week-09/model_training.md`  
> **Module:** `ml.training.train`  
> **Script:** `python -m ml.training.train`  

---

## 1. Reproducible Training Pipeline Architecture

The model training pipeline is architected for deterministic reproducibility. It follows a clean pipeline sequence without hidden state or interactive dependencies:

```
[Processed Monthly CSV]
          │
          ▼
   EnergyDataLoader ────► Validates Schema & Chronological Order
          │
          ▼
Chronological Split ───► Train: 2016-01 to 2016-12 (N=12)
          │               Val:   2017-01 to 2017-12 (N=12)
          │
          ▼
FeatureEngineeringPipeline ──► Extracts ['sin_month', 'cos_month', 'is_summer']
          │
          ├──► Fit Baseline Models (Historical Mean, Seasonal Naive)
          │
          ├──► Fit Linear Regression (OLS)
          │
          ├──► Evaluate Validation Benchmark on Unseen 2017 Records
          │
          ├──► Save Serialized Artifacts (.joblib)
          │
          └──► Generate Machine Metadata & Human Evaluation Reports
```

---

## 2. Chronological Split Strategy

In temporal forecasting, random sampling (e.g., standard `train_test_split(shuffle=True)`) creates catastrophic data leakage: training on February 2017 to predict January 2017 allows future weather and seasonal patterns to leak into past predictions.

EnerVision implements a strict chronological split:

- **Training Period:** 2016-01-01 to 2016-12-01 (12 observations)
- **Validation Period:** 2017-01-01 to 2017-12-01 (12 observations)
- **Cutoff Date:** `2017-01-01`
- **Leakage Audit:** $0$ overlapping records; validation features are evaluated strictly on observations dated $\ge 2017-01-01$.

---

## 3. Baseline Models Specification

To evaluate whether machine learning adds measurable value, two heuristic baselines were implemented in `ml.training.baseline`:

### 3.1 Baseline 1: Historical Mean Baseline (`HistoricalMeanBaseline`)
- **Definition:** Predicts the constant arithmetic mean of all training observations.
- **Formula:** $\hat{y}_t = \bar{y}_{\text{train}} = \frac{1}{N_{\text{train}}} \sum_{i=1}^{N_{\text{train}}} y_i$
- **Fitted Parameter:** $\bar{y}_{\text{train}} = 532,840.08$ kWh
- **Purpose:** Represents the absolute minimal benchmark of statistical knowledge.

### 3.2 Baseline 2: Seasonal Naive Baseline (`SeasonalNaiveBaseline`)
- **Definition:** Predicts the consumption of the exact same calendar month from the preceding year (lag $t - 12$).
- **Formula:** $\hat{y}_{Y, m} = y_{Y-1, m}$
- **Purpose:** Strong domain benchmark that captures annual cooling/heating cycles without training complex mathematical functions.

---

## 4. Primary Machine Learning Model: Linear Regression

Ordinary Least Squares (OLS) Linear Regression was selected as the first working model due to its high interpretability, computational efficiency, and transparent parameter weights.

### Fitted Formula

$$\hat{y}_m = \beta_0 + \beta_1 \cdot \sin(\theta_m) + \beta_2 \cdot \cos(\theta_m) + \beta_3 \cdot \text{is\_summer}$$

Where $\theta_m = \frac{2\pi \cdot m}{12}$.

### Learned Model Parameters

- **Intercept ($\beta_0$):** `346,903.04` kWh
- **Coefficient $\beta_1$ (`sin_month`):** `-88,485.45`
- **Coefficient $\beta_2$ (`cos_month`):** `-121,650.96`
- **Coefficient $\beta_3$ (`is_summer`):** `+485,380.00`

### Parameter Interpretation

1. **Base Baseline Load ($\beta_0 = 346,903$ kWh):** Represents the non-seasonal base electrical load of the office building (lighting, servers, standard office equipment).
2. **Cooling Surge Impact ($\beta_3 = +485,380$ kWh):** Directly quantifies the massive seasonal air-conditioning demand, adding nearly half a million kWh per month during June–September.
3. **Harmonic Oscillations ($\beta_1, \beta_2$):** Shapes the smooth ramp-up in spring and gradual taper in autumn.

---

## 5. Serialized Model Artifacts

Artifacts are versioned and stored under `ml/models/`:

| Filename | Type | Size | Description |
| :--- | :--- | :---: | :--- |
| `linear_regression_v1.joblib` | Scikit-learn Model | 943 B | Fitted `LinearRegression` estimator. |
| `feature_pipeline_v1.joblib` | Preprocessing Pipeline | 181 B | Fitted `FeatureEngineeringPipeline`. |
| `seasonal_naive_baseline_v1.joblib` | Baseline Estimator | 550 B | Fitted `SeasonalNaiveBaseline`. |
| `model_metadata_v1.json` | JSON Metadata | 3.2 KB | Complete data provenance, parameters, and audit trail. |

---
*EnerVision Graduation Project — Machine Learning Documentation*
