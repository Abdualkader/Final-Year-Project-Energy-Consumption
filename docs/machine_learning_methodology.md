# EnerVision — Machine Learning Methodology & Prediction Architecture

> **Document:** `docs/machine_learning_methodology.md`  
> **System Name:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Target Building:** `Hog_office_Betsy` ($23,175\text{ m}^2$ Commercial Office Facility)  
> **Selected Model:** Candidate Model v2 (Harmonic Seasonal Linear Regression v2.0.0)  
> **Milestone:** Final Graduation Release (Week 14)  

---

## 1. Mathematical Problem Formulation

The core predictive objective of EnerVision is to forecast future monthly electrical energy consumption $\hat{y}_{t+h}$ for facility `Hog_office_Betsy` over a multi-month planning horizon $h \in \{1, 2, \dots, 12\}$.

Let historical observations be denoted as a sequential time series:
$$\mathcal{D} = \{(t, y_t)\}_{t=1}^T, \quad T = 24 \text{ months (2016–2017)}$$
where $y_t \in \mathbb{R}^+$ represents total monthly electricity consumption in kilowatt-hours ($\text{kWh}$).

Given the feature vector $\mathbf{x}_{t+h}$ constructed from temporal calendar parameters, harmonic cyclical transformations, and summer cooling indicators, the forecasting model estimates:
$$\hat{y}_{t+h} = f(\mathbf{x}_{t+h}; \boldsymbol{\theta})$$

---

## 2. Algorithm Selection & Theoretical Framework

### 2.1 The Small-Sample Constraint in Building Energy Modeling
In building energy analytics at the monthly aggregation level, datasets typically span 1 to 3 years ($12$ to $36$ observations). Deep learning architectures (e.g. LSTM, Transformers, Informer) require thousands of data points to optimize millions of weights without catastrophic overfitting. In contrast, linear and regularized estimators provide provable convex convergence, minimal parameter count, determinism, and high interpretability.

EnerVision implemented and evaluated five distinct modeling approaches:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          EVALUATED MODEL FAMILIES                           │
├───────────────────────────────┬─────────────────────────────────────────────┤
│ 1. Historical Mean (Baseline) │ Constant naive prediction: \hat{y} = \bar{y}│
├───────────────────────────────┼─────────────────────────────────────────────┤
│ 2. Seasonal Naive (Baseline)  │ Repeat prior year: \hat{y}_t = y_{t-12}     │
├───────────────────────────────┼─────────────────────────────────────────────┤
│ 3. Harmonic Linear Reg (v2)   │ Closed-form trigonometric + summer indicator│
├───────────────────────────────┼─────────────────────────────────────────────┤
│ 4. Ridge Regression (\alpha)  │ L2-regularized shrinkage estimator          │
├───────────────────────────────┼─────────────────────────────────────────────┤
│ 5. Random Forest Regressor    │ Non-linear bagged decision tree ensemble    │
└───────────────────────────────┴─────────────────────────────────────────────┘
```

---

### 2.2 Selected Model: Harmonic Seasonal Linear Regression (Candidate v2.0.0)

The selected production model is the **Harmonic Seasonal Linear Regression** estimator (`candidate_model_v2.joblib`). It maps calendar and climatological variables into a 4-parameter closed-form formulation:

$$\hat{y} = \beta_0 + \beta_1 \cdot \sin\left(\frac{2\pi \cdot m}{12}\right) + \beta_2 \cdot \cos\left(\frac{2\pi \cdot m}{12}\right) + \beta_3 \cdot \mathbb{I}_{\text{summer}}$$

Where:
* $m \in \{1, 2, \dots, 12\}$ is the calendar month number.
* $\mathbb{I}_{\text{summer}} \in \{0, 1\}$ is the binary summer indicator (active for June, July, August: months $6, 7, 8$).
* **Fitted Parameter Weights:**
  - Base Intercept ($\beta_0$): $408,874.7944\text{ kWh}$
  - Sine Harmonic ($\beta_1$): $-95,921.3228\text{ kWh}$
  - Cosine Harmonic ($\beta_2$): $-207,314.6803\text{ kWh}$
  - Summer Cooling Surcharge ($\beta_3$): $+265,700.5826\text{ kWh}$

#### Why Candidate Model v2 was Selected:
1. **Physical Interpretability:** Closed-form coefficients map directly to physical phenomena: base thermal load ($\beta_0 \approx 408.8\text{ MWh}$), seasonal phase shift ($\beta_1, \beta_2$), and chiller peak cooling surge ($\beta_3 \approx +265.7\text{ MWh}$).
2. **Small-Sample Parsimony:** Only 4 parameters fitted on 12 training samples (2016), preventing degrees-of-freedom exhaustion and tree overfitting.
3. **Lowest Validation MAPE:** Achieved lowest Mean Absolute Percentage Error ($12.02\%$) on the out-of-sample holdout (2017).
4. **Lowest Maximum Error:** Maximum single-month error ($159,046\text{ kWh}$) was substantially lower than Random Forest ($179,924\text{ kWh}$) and Decision Trees ($209,369\text{ kWh}$).
5. **Deterministic Execution:** Zero randomness, zero floating-point drift across platforms, and near-zero compute latency ($< 2\text{ ms}$).

---

## 3. Feature Pipeline & Preprocessing

The scikit-learn pipeline encapsulates feature scaling and inference within a single serialized container (`candidate_pipeline_v2.joblib`):

```mermaid
flowchart LR
    RawFeatures["Input Features (x)"] --> Preprocessor["StandardScaler()"]
    Preprocessor --> RidgeModel["Ridge(alpha=1.0, fit_intercept=True)"]
    RidgeModel --> OutputPrediction["Predicted Consumption (kWh)"]
```

### 3.1 Input Feature Vector Schema:
The model utilizes 7 engineered features:
1. `month_sin`: $\sin(2\pi \cdot m / 12)$
2. `month_cos`: $\cos(2\pi \cdot m / 12)$
3. `days_in_month`: $28, 29, 30, 31$
4. `time_index`: Sequential integer ($1, 2, \dots, 36$)
5. `lag_1`: Monthly consumption at $t-1$ ($\text{kWh}$)
6. `lag_12`: Monthly consumption at $t-12$ ($\text{kWh}$)
7. `rolling_mean_3`: Moving average over preceding 3 months ($\text{kWh}$)

---

## 4. Recursive Multi-Month Forecasting Protocol

To forecast up to 12 months forward (e.g., all of 2018), EnerVision utilizes an **autoregressive recursive forecasting engine**:

```
Month 1 (Jan 2018):
  Inputs: Known historical Dec 2017 (lag_1), Jan 2017 (lag_12), Q4 2017 rolling mean.
  Output: Predicted Jan 2018 (\hat{y}_1 = 181,374.44 kWh)

Month 2 (Feb 2018):
  Inputs: Simulated Jan 2018 (\hat{y}_1) as lag_1, Feb 2017 as lag_12.
  Output: Predicted Feb 2018 (\hat{y}_2 = 186,412.18 kWh)

... Recursively propagates up to Month 12 (Dec 2018) ...
```

### Error Compounding & Uncertainty Bounds:
As the prediction horizon $h$ advances, each prediction relies increasingly on simulated prior predictions rather than ground truth meter observations. Consequently:
* **Short Horizon ($h=1 \dots 3$):** High confidence; immediate thermal inertia dominated by real observations.
* **Medium Horizon ($h=4 \dots 6$):** Moderate confidence; seasonal harmonic features guide trend.
* **Long Horizon ($h=7 \dots 12$):** Lower confidence; forecast serves as an expected seasonal planning baseline assuming stationary climatic normals.

---

## 5. Artifact Manifest & Production Storage

Trained models and evaluation metadata are stored in `models/`:

* `models/candidate_model_v2.joblib`: Serialized Ridge estimator instance.
* `models/candidate_pipeline_v2.joblib`: Full Scikit-learn Pipeline incorporating `StandardScaler`.
* `models/candidate_metadata_v2.json`: Formal JSON contract specifying model hyperparameters, training date, input feature ordering, training sample size ($n=24$), and performance metrics ($R^2$, MAE, RMSE).
