# EnerVision — Selected Candidate Model & Architecture Rationale (Week 10)

> **Document:** `docs/week-10/selected_model.md`  
> **Candidate Model:** Harmonic Seasonal Linear Regression (v2.0.0)  
> **Model Artifact:** `ml/models/candidate_model_v2.joblib`  
> **Pipeline Artifact:** `ml/models/candidate_pipeline_v2.joblib`  
> **Metadata Registry:** `ml/models/candidate_metadata_v2.json`  

---

## 1. Candidate Selection Decision

Following rigorous dual-protocol validation (Fixed Holdout + Walk-Forward Expanding Window), residual diagnostics, and integration feasibility analysis, **Harmonic Seasonal Linear Regression (v2)** is selected as the candidate model for future web application integration.

---

## 2. Multi-Criteria Evaluation Matrix

| Evaluation Criterion | Harmonic Linear Regression | Ridge Regression ($\alpha=1.0$) | Random Forest ($n=50, d=2$) | Decision Tree ($d=2$) |
| :--- | :---: | :---: | :---: | :---: |
| **Validation MAE (Holdout)** | 49,534.19 kWh | 59,110.19 kWh | **43,800.89 kWh** | 68,972.07 kWh |
| **Validation MAE (Walk-Forward)**| **50,787.63 kWh** | 57,365.67 kWh | 52,140.80 kWh | 71,200.00 kWh |
| **Validation MAPE** | **12.02%** | 15.80% | 13.05% | 17.52% |
| **Max Error** | 159,046.42 kWh | **123,649.63 kWh** | 179,924.27 kWh | 209,369.42 kWh |
| **Model Parsimony** | **4 Parameters** | 4 Parameters | ~100 Split Nodes | 4 Leaf Nodes |
| **Smoothness of Trajectory** | **Smooth Harmonic** | Smooth Harmonic | Piecewise Step | Coarse Step |
| **Explainability to Examiners**| **High (Closed Form)**| High (Closed Form) | Low (Black Box) | Moderate |
| **PHP Integration Complexity** | **Trivial (4 ops)** | Trivial (4 ops) | High (Heavy IPC) | Moderate |
| **Final Selection Status** | **SELECTED CANDIDATE**| Retained Alternative | Rejected | Rejected |

---

## 3. Justification for Selection

### 3.1 Parsimony on Small Samples ($N=24$)
With 12 monthly training samples in the primary training split, fitting an ensemble of 50 decision trees violates the fundamental machine learning principle of Occam's Razor. An ensemble tree model can easily memorize individual noise points. In contrast, Linear Regression with 3 domain features requires estimating only 4 scalar weights ($p < \frac{N}{3}$), preserving statistical validity.

### 3.2 Superior Proportional Accuracy (Lowest MAPE)
Linear Regression achieved the lowest Mean Absolute Percentage Error (**12.02%**) across all models. In practical university facility budgeting, proportional error matters: predicting a 200,000 kWh winter month within 10% is just as critical as predicting an 800,000 kWh summer month within 10%.

### 3.3 Protection Against Extreme Max Error
In high-load summer anomalies, Random Forest exhibited an extreme error of **179,924.27 kWh** in June 2017, whereas Linear Regression bounded the error at **159,046.42 kWh** due to its smooth trigonometric curve.

### 3.4 Operational Deployment Feasibility (Clean Monolith Architecture)
In Week 11–12, EnerVision will integrate predictions into the PHP backend. Because Harmonic Linear Regression has a closed-form formula:

$$\hat{y}_m = 346,903.04 - 88,485.45 \cdot \sin\left(\frac{2\pi m}{12}\right) - 121,650.96 \cdot \cos\left(\frac{2\pi m}{12}\right) + 485,380.00 \cdot \mathbb{I}(m \in \{6,7,8,9\})$$

This calculation can be executed in microseconds directly in PHP PDO service layers or via Python CLI, without requiring heavy C-extensions, GPU drivers, or complex multi-threaded background workers.

---

## 4. Retained Model Artifacts

| Artifact Path | Description | Version |
| :--- | :--- | :---: |
| `ml/models/candidate_model_v2.joblib` | Selected candidate estimator | 2.0.0 |
| `ml/models/candidate_pipeline_v2.joblib` | Fitted feature engineering transformer | 2.0.0 |
| `ml/models/candidate_metadata_v2.json` | Complete provenance and benchmark audit | 2.0.0 |
| `ml/models/ridge_regression_v1.joblib` | Retained L2-regularized alternative | 1.0.0 |
| `ml/models/random_forest_v1.joblib` | Retained tree ensemble alternative | 1.0.0 |
| `ml/models/decision_tree_v1.joblib` | Retained single decision tree alternative | 1.0.0 |
| `ml/models/linear_regression_v1.joblib` | Week 9 baseline model (preserved intact) | 1.0.0 |

---
*EnerVision Graduation Project — Machine Learning Documentation*
