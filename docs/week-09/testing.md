# EnerVision — ML Pipeline Testing & Reproducibility Guide (Week 9)

> **Document:** `docs/week-09/testing.md`  
> **Test Runner:** `pytest` (v9.1.1, Python 3.13)  
> **Configuration File:** `pytest.ini`  
> **Test File:** `ml/tests/test_ml_pipeline.py`  

---

## 1. Test Architecture & Coverage

The Week 9 ML automated test suite ensures system reliability across the entire data-loading, feature-engineering, model-training, metric-calculation, and inference lifecycle.

The suite contains **15 automated tests** organized into 6 functional domains:

| Domain | Test Function | Purpose / Assertion |
| :--- | :--- | :--- |
| **Dataset Loading** | `test_data_loader_on_real_dataset` | Validates that real dataset has exactly 24 records, required schema, positive values, and strict monotonic dates. |
| **Data Validation** | `test_data_loader_missing_file` | Verifies `FileNotFoundError` raised when CSV file path does not exist. |
| **Data Validation** | `test_data_loader_missing_columns` | Verifies `DatasetValidationError` raised when required schema columns are omitted. |
| **Data Validation** | `test_data_loader_invalid_numeric_values` | Verifies `DatasetValidationError` raised when consumption has negative values or nulls. |
| **Data Validation** | `test_data_loader_non_chronological` | Verifies `DatasetValidationError` raised when records are out of chronological order. |
| **Splitting Strategy** | `test_chronological_train_val_split` | Asserts exact 12-sample partition (2016 vs 2017) and strict temporal non-overlap ($t_{\text{train}} < t_{\text{val}}$). |
| **Feature Pipeline** | `test_feature_pipeline_transformation_shapes` | Asserts output matrix dimensions $(12, 3)$, column names, and absence of nulls/infinities. |
| **Feature Pipeline** | `test_feature_pipeline_cyclical_math` | Tests exact mathematical correctness of $\sin(\theta)$ and $\cos(\theta)$ against unit circle trigonometry. |
| **Baseline Models** | `test_historical_mean_baseline` | Validates that Historical Mean predicts constant training arithmetic average. |
| **Baseline Models** | `test_seasonal_naive_baseline` | Validates month lookup table correctly maps target month to prior year's observed value. |
| **Model Serialization** | `test_linear_regression_training_and_serialization` | Fits model, dumps to temporary `.joblib` file, reloads, and asserts exact prediction parity ($< 10^{-6}$). |
| **Evaluation Metrics** | `test_metric_calculations_known_values` | Verifies MAE, RMSE, Mean Bias, Max Error against hand-calculated analytical vectors. |
| **Evaluation Metrics** | `test_metric_calculations_mismatch` | Verifies `ValueError` raised on length mismatch between ground truth and prediction vectors. |
| **Inference Engine** | `test_energy_predictor` | Validates single-month and range forecasting of `EnergyPredictor` class. |
| **Inference Engine** | `test_energy_predictor_invalid_inputs` | Verifies `PredictionError` raised for months $< 1$ or $> 12$ and invalid year boundaries. |

---

## 2. Execution Instructions

### 2.1 Running the ML Test Suite Alone
```bash
pytest ml/tests/test_ml_pipeline.py -v
```

### 2.2 Running All Project Tests (Regression Verification)
```bash
pytest -v
```
*Executes all 72 Python tests covering ML pipelines, backend REST APIs, MySQL schema, and data preprocessing.*

### 2.3 Running Backend PHP Tests
```bash
& "C:\xampp\php\php.exe" tests/test_backend.php
& "C:\xampp\php\php.exe" tests/test_csv_import.php
```
*Executes all 71 PHP unit and integration tests covering database transactions, energy management, CSV imports, and dashboard analytics.*

---

## 3. Step-by-Step Pipeline Reproduction

To reproduce all Week 9 ML artifacts and figures from scratch:

1. **Execute Model Training:**
   ```bash
   python -m ml.training.train
   ```
   *Generates:*
   - `ml/models/linear_regression_v1.joblib`
   - `ml/models/feature_pipeline_v1.joblib`
   - `ml/models/seasonal_naive_baseline_v1.joblib`
   - `ml/models/model_metadata_v1.json`
   - `ml/evaluation/evaluation_metrics.json`
   - `ml/evaluation/evaluation_report.md`
   - `ml/evaluation/validation_predictions.csv`

2. **Generate Evaluation Visualizations:**
   ```bash
   python -m ml.evaluation.visualize
   ```
   *Generates:*
   - `ml/evaluation/figures/actual_vs_predicted.png`
   - `ml/evaluation/figures/residuals_analysis.png`
   - `ml/evaluation/figures/baseline_comparison.png`

3. **Run Standalone Inference:**
   ```bash
   # Predict single future month (e.g. July 2018)
   python -m ml.prediction.predict --year 2018 --month 7

   # Predict 12-month future horizon
   python -m ml.prediction.predict --year 2018 --month 1 --periods 12
   ```

---
*EnerVision Graduation Project — Machine Learning Documentation*
