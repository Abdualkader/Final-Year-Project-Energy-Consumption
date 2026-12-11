# EnerVision — Model Comparison & Reliability Testing Guide (Week 10)

> **Document:** `docs/week-10/testing.md`  
> **Test Runners:** `pytest` (Python 3.13) & Native PHP (PHP 8.2)  
> **Test File:** `ml/tests/test_model_comparison.py`  

---

## 1. Test Architecture & Coverage

The Week 10 test suite validates model comparison pipelines, deterministic training, artifact serialization, metadata schemas, and absence of target leakage.

### Test Matrix (`ml/tests/test_model_comparison.py`)

| Test Function | Target Functionality | Verification Criteria | Status |
| :--- | :--- | :--- | :---: |
| `test_comparison_engine_fixed_holdout` | `ModelComparisonEngine.run_fixed_holdout_comparison` | Returns $\ge 6$ models, correct schema, 12 validation samples each. | **PASSED** |
| `test_comparison_engine_walk_forward` | `ModelComparisonEngine.run_walk_forward_validation` | Evaluates 12 monthly walk-forward iterations without failure. | **PASSED** |
| `test_training_determinism` | `LinearRegression` training | Repeated training runs produce bit-for-bit identical intercept and coefficients. | **PASSED** |
| `test_candidate_v2_artifacts_exist_and_load` | `joblib.load('candidate_model_v2.joblib')` | Artifact exists, loads correctly, implements `predict()`, produces positive output. | **PASSED** |
| `test_candidate_metadata_schema` | `candidate_metadata_v2.json` | Contains all required keys: `candidate_status`, `formula`, `selection_rationale`, `rankings`. | **PASSED** |
| `test_week_9_artifacts_preserved` | Week 9 v1 model preservation | Asserts `linear_regression_v1.joblib` and `model_metadata_v1.json` are NOT overwritten or deleted. | **PASSED** |
| `test_alternative_models_saved` | Alternative artifacts verification | Checks `ridge_regression_v1.joblib`, `random_forest_v1.joblib`, `decision_tree_v1.joblib` exist. | **PASSED** |
| `test_residual_analysis_properties` | `ModelComparisonEngine.analyze_residuals` | Residuals cover 12 months, zero nulls, mean bias matches $-38,602.87$ kWh. | **PASSED** |
| `test_no_target_leakage_in_feature_construction` | `FeatureEngineeringPipeline` | Feature vector for month $t$ is invariant to target value $y$. | **PASSED** |

---

## 2. Test Execution Commands

### 2.1 Run Week 10 Tests Alone
```powershell
pytest ml/tests/test_model_comparison.py -v
```

### 2.2 Run Full Python Regression Suite (81 Tests)
```powershell
pytest -v
```

### 2.3 Run PHP Backend & CSV Import Verification (71 Tests)
```powershell
& "C:\xampp\php\php.exe" tests/test_backend.php
& "C:\xampp\php\php.exe" tests/test_csv_import.php
```

---

## 3. End-to-End Pipeline Reproduction

To reproduce all Week 10 comparison tables, candidate artifacts, and figures:

1. **Run Model Comparison Engine:**
   ```powershell
   python -m ml.evaluation.comparison
   ```
   *Generates:*
   - `ml/evaluation/week_10_model_comparison_holdout.csv`
   - `ml/evaluation/week_10_model_comparison_walk_forward.csv`
   - `ml/evaluation/week_10_residuals_breakdown.csv`
   - `ml/evaluation/week_10_model_comparison.json`
   - `ml/evaluation/week_10_evaluation_report.md`

2. **Serialize Candidate v2 & Alternative Models:**
   ```powershell
   python -m ml.training.train_candidate
   ```
   *Generates:*
   - `ml/models/candidate_model_v2.joblib`
   - `ml/models/candidate_pipeline_v2.joblib`
   - `ml/models/candidate_metadata_v2.json`
   - `ml/models/ridge_regression_v1.joblib`
   - `ml/models/random_forest_v1.joblib`
   - `ml/models/decision_tree_v1.joblib`

3. **Render Publication Evaluation Figures:**
   ```powershell
   python -m ml.evaluation.visualize_week10
   ```
   *Generates:*
   - `ml/evaluation/figures/week_10_model_comparison.png`
   - `ml/evaluation/figures/week_10_residuals_vs_fitted.png`
   - `ml/evaluation/figures/week_10_residual_distribution.png`
   - `ml/evaluation/figures/week_10_walk_forward_vs_holdout.png`

---
*EnerVision Graduation Project — Machine Learning Documentation*
