# EnerVision — Standalone Python Prediction Service (Week 11)

> **Document:** `docs/week-11/prediction_service.md`  
> **Module:** `ml/prediction/predict.py`  
> **Selected Model:** Harmonic Seasonal Linear Regression (`candidate_model_v2.joblib`, v2.0.0)  
> **Target Building:** `Hog_office_Betsy` (Primary Electricity Meter)  
> **Status:** Production-Ready Subprocess Inference Engine  

---

## 1. Executive Summary & Architectural Role

In Week 11, the evaluated and selected candidate model from Week 10 (**Harmonic Seasonal Linear Regression v2.0.0**) was operationalized into a standalone, reproducible, and leak-free prediction module.

The Python Prediction Service encapsulates:
1. **Model Deserialization & Integrity Verification:** Loads candidate model, pipeline transformer, and JSON metadata with boundary validation.
2. **Historical Data Validation:** Validates the schema, continuity, and positivity of historical meter observations (`data/processed/monthly_energy_consumption.csv`).
3. **Leak-Free Harmonic Feature Engineering:** Generates exact trigonometric and cooling surge features identical to the Week 10 training pipeline.
4. **Recursive & Direct Horizon Forecasting:** Supports direct multi-month forecasting up to 12 months ahead, with recursive lag capabilities should autoregressive models be used.
5. **Standardized JSON Contract:** Emits clean, machine-parseable JSON responses to standard output while redirecting logging and system diagnostics away from application channels.

---

## 2. Prediction Mathematical Formulation & Behavior

### 2.1 Target Variable
- **Target Variable:** Cumulative monthly electricity consumption in kilowatt-hours ($\text{kWh}$).
- **Target Building ID:** `Hog_office_Betsy`
- **Meter Type:** Primary Electricity Meter (`electricity`)
- **Unit of Measurement:** $\text{kWh}$ (floating-point decimal, stored to 3 decimal places).

### 2.2 Mathematical Closed-Form Equation
The candidate model evaluates electricity consumption as a function of annual seasonality and summer thermal cooling demand:

$$\hat{y}_m = \beta_0 + \beta_1 \sin\left(\frac{2\pi m}{12}\right) + \beta_2 \cos\left(\frac{2\pi m}{12}\right) + \beta_3 \cdot \mathbb{I}(m \in \{6, 7, 8, 9\})$$

Where empirical coefficients fitted on authentic BDG2 records are:
- $\beta_0 = 408,874.7944$ (Base building load intercept)
- $\beta_1 = -95,921.3228$ (Trigonometric sine cyclical component)
- $\beta_2 = -207,314.6803$ (Trigonometric cosine cyclical component)
- $\beta_3 = +265,700.5826$ (Summer cooling surge coefficient for June through September)

### 2.3 Physical Constraint Clamping
Because electricity consumption cannot be negative in a non-generating commercial office facility, the prediction module strictly enforces a non-negativity constraint:

$$\hat{y}_{\text{final}} = \max(0.0, \, \text{round}(\hat{y}_m, 3))$$

---

## 3. Supported Forecast Horizon & Methodological Limits

| Parameter | Supported Range | Methodological Justification |
| :--- | :---: | :--- |
| **Minimum Horizon** | 1 Month | Single-step forward forecast (e.g. next calendar month). |
| **Default Horizon** | 1 Month | Standard monthly billing cycle forecasting. |
| **Maximum Tested Horizon** | 12 Months | Exactly 1 full seasonal calendar cycle. Supported without error drift because calendar harmonics are direct. |
| **Unsupported Horizon** | $> 12$ Months | Explicitly rejected with `UNSUPPORTED_FORECAST_HORIZON`. Forecasting multi-year trajectories from 2 years of baseline data risks compounding unobserved drift. |

### Limitations of Multi-Month Forecasting
1. **Stationary Weather Assumption:** The harmonic model assumes regular annual seasonality. Extreme weather anomalies (e.g., unprecedented heatwaves) are not reflected without dynamic external weather sensors.
2. **Occupancy & Structural Invariance:** Projections assume consistent academic/office scheduling without long-term tenant changes or solar PV retrofits.
3. **No Fabricated Confidence Intervals:** The system does not invent arbitrary standard deviation bands. Only deterministic point forecasts derived from scikit-learn estimators are emitted.

---

## 4. Input & Output Contract

### 4.1 Input Specification
The module accepts inputs via command-line arguments, JSON string (`--input-json`), or standard input (`--stdin`).

```json
{
  "year": 2018,
  "month": 1,
  "periods": 3,
  "building_id": "Hog_office_Betsy",
  "meter_id": "electricity"
}
```

### 4.2 Output Specification (Success Schema)
```json
{
  "status": "success",
  "building_id": "Hog_office_Betsy",
  "meter_id": "electricity",
  "model_name": "Harmonic Seasonal Linear Regression",
  "model_version": "2.0.0",
  "target_variable": "consumption_kwh",
  "units": "kWh",
  "forecast_horizon_months": 3,
  "start_year": 2018,
  "start_month": 1,
  "end_year": 2018,
  "end_month": 3,
  "predictions": [
    {
      "prediction_date": "2018-01-01",
      "prediction_year": 2018,
      "prediction_month": 1,
      "predicted_consumption_kwh": 181374.437,
      "raw_model_output_kwh": 181374.437,
      "features": {
        "sin_month": 0.5,
        "cos_month": 0.866025,
        "is_summer": 0.0
      },
      "units": "kWh"
    },
    {
      "prediction_date": "2018-02-01",
      "prediction_year": 2018,
      "prediction_month": 2,
      "predicted_consumption_kwh": 222147.191,
      "raw_model_output_kwh": 222147.1907,
      "features": {
        "sin_month": 0.866025,
        "cos_month": 0.5,
        "is_summer": 0.0
      },
      "units": "kWh"
    },
    {
      "prediction_date": "2018-03-01",
      "prediction_year": 2018,
      "prediction_month": 3,
      "predicted_consumption_kwh": 312953.472,
      "raw_model_output_kwh": 312953.4716,
      "features": {
        "sin_month": 1.0,
        "cos_month": 0.0,
        "is_summer": 0.0
      },
      "units": "kWh"
    }
  ],
  "validation": {
    "historical_data_verified": true,
    "historical_sample_count": 24,
    "model_artifact_verified": true,
    "horizon_supported": true
  },
  "generation_timestamp": "2026-11-01T18:40:36.192176+00:00",
  "notes": "EnerVision ML Inference Engine (Model: Harmonic Seasonal Linear Regression v2.0.0). Forecast Horizon: 3 month(s). Historical Baseline: 24 observations."
}
```

### 4.3 Output Specification (Error Schema)
```json
{
  "status": "error",
  "error_code": "MONTH_OUT_OF_RANGE",
  "message": "Invalid month: 13. Must be an integer between 1 and 12.",
  "details": {
    "month": 13
  }
}
```

---

## 5. Required Model Files & Assets

| File Path | Purpose | Format | Size |
| :--- | :--- | :---: | :---: |
| `ml/models/candidate_model_v2.joblib` | Serialized LinearRegression estimator | Binary Joblib | ~943 bytes |
| `ml/models/candidate_pipeline_v2.joblib` | Serialized FeatureEngineeringPipeline | Binary Joblib | ~181 bytes |
| `ml/models/candidate_metadata_v2.json` | Provenance, formula, and metrics registry | UTF-8 JSON | ~5.7 KB |
| `data/processed/monthly_energy_consumption.csv` | BDG2 historical monthly consumption baseline | CSV | ~2.6 KB |

---

## 6. How to Run the Service

### 6.1 Direct CLI Invocation
```bash
# Single month prediction for January 2018 in JSON format
python ml/prediction/predict.py --year 2018 --month 1 --json

# 6-month forecast starting in July 2018
python ml/prediction/predict.py --year 2018 --month 7 --periods 6 --json

# Diagnostic validation check only
python ml/prediction/predict.py --validate-only
```

### 6.2 Standard Input (Piped JSON) Invocation
```bash
echo '{"year": 2018, "month": 8, "periods": 2}' | python ml/prediction/predict.py --stdin --json
```

---
*EnerVision Graduation Project — Machine Learning Engineering Documentation*
