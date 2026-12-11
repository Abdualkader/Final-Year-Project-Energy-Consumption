# EnerVision — Prediction Database Storage & History (Week 11)

> **Document:** `docs/week-11/prediction_storage.md`  
> **Table:** `predictions`  
> **Database Engine:** MySQL 8.0+ / MariaDB 10.4+ (InnoDB, UTF-8 MB4)  
> **Service:** `backend/services/PredictionService.php`  
> **Migration Script:** `database/migrations/week_11_predictions_update.sql`  

---

## 1. Relational Table Schema

The `predictions` table stores all ML-generated monthly energy forecasts:

```sql
CREATE TABLE `predictions` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `building_id` VARCHAR(100) NOT NULL,
    `meter_id` VARCHAR(50) NOT NULL DEFAULT 'electricity',
    `prediction_date` DATE NOT NULL COMMENT 'First day of target prediction month',
    `prediction_month` TINYINT UNSIGNED NOT NULL,
    `prediction_year` SMALLINT UNSIGNED NOT NULL,
    `predicted_consumption_kwh` DECIMAL(14, 3) NOT NULL,
    `model_name` VARCHAR(100) NOT NULL DEFAULT 'LinearRegression',
    `model_version` VARCHAR(50) NULL DEFAULT '1.0',
    `notes` TEXT NULL,
    `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY `unique_pred_building_meter_year_month` (`building_id`, `meter_id`, `prediction_year`, `prediction_month`),
    INDEX `idx_pred_building_meter` (`building_id`, `meter_id`),
    INDEX `idx_pred_year_month` (`prediction_year`, `prediction_month`),
    INDEX `idx_pred_date` (`prediction_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

---

## 2. Week 11 Schema Migration & Idempotency Constraint

### 2.1 Unique Constraint Migration
To prevent accidental duplicate rows when users refresh or retry forecast requests, a composite unique key was added via `database/migrations/week_11_predictions_update.sql`:

```sql
ALTER TABLE `predictions` 
ADD UNIQUE KEY `unique_pred_building_meter_year_month` 
(`building_id`, `meter_id`, `prediction_year`, `prediction_month`);
```

### 2.2 Idempotent Upsert Behavior
In `PredictionService::saveOrUpdatePrediction()`, database operations use MySQL's atomic `ON DUPLICATE KEY UPDATE` syntax:

```sql
INSERT INTO predictions (
    building_id, meter_id, prediction_date, prediction_month,
    prediction_year, predicted_consumption_kwh, model_name,
    model_version, notes
) VALUES (
    :building_id, :meter_id, :prediction_date, :prediction_month,
    :prediction_year, :predicted_consumption_kwh, :model_name,
    :model_version, :notes
)
ON DUPLICATE KEY UPDATE
    prediction_date           = VALUES(prediction_date),
    predicted_consumption_kwh = VALUES(predicted_consumption_kwh),
    model_name                = VALUES(model_name),
    model_version             = VALUES(model_version),
    notes                     = VALUES(notes);
```

#### Duplicate-Handling Guarantees
- **First Request:** Inserts a new record, assigns an auto-incrementing `id`, and sets `created_at`.
- **Subsequent Requests (Retries):** Detects existing key `(building_id, meter_id, prediction_year, prediction_month)`, updates the predicted consumption and metadata in-place, and **preserves the existing primary key ID**.
- **No Table Bloat:** Repeated forecast executions for the same 12-month period result in exactly 12 records in the table, never 24 or 36.

---

## 3. History Retrieval & Backend Operations

### 3.1 Paginated History (`getHistory`)
Retrieves chronological prediction history ordered with most recent target forecast dates first:
```php
$history = $predictionService->getHistory($buildingId = 'Hog_office_Betsy', $limit = 50, $offset = 0);
// Returns:
// [
//   'total_records' => 12,
//   'limit'         => 50,
//   'offset'        => 0,
//   'records'       => [...]
// ]
```

### 3.2 Detail Inspection with Historical Comparison (`getPredictionDetails`)
When inspecting a prediction record, `getPredictionDetails($id)` checks whether an authentic meter reading exists in `energy_data` for that target calendar month.

If an overlapping historical observation exists:
```json
{
  "id": 43,
  "building_id": "Hog_office_Betsy",
  "prediction_date": "2017-07-01",
  "prediction_year": 2017,
  "prediction_month": 7,
  "predicted_consumption_kwh": 902075.734,
  "model_name": "Harmonic Seasonal Linear Regression",
  "model_version": "2.0.0",
  "comparison": {
    "has_actual": true,
    "actual_energy_data_id": 19,
    "actual_consumption_kwh": 911248.152,
    "error_kwh": -9172.418,
    "absolute_error_kwh": 9172.418,
    "percentage_error_pct": 1.01
  }
}
```
If the prediction is for a future period (e.g. 2018):
```json
{
  "comparison": {
    "has_actual": false,
    "note": "No historical meter observation recorded for this future date."
  }
}
```

### 3.3 Handling of Empty Predictions State
When no predictions exist for a building or year:
- Backend methods (`getAll`, `getByYear`, `getHistory`) return empty arrays (`[]`) with `total_records: 0`.
- API controllers emit HTTP `200 OK` with `success: true` and a user-friendly message (`"Retrieved 0 prediction records."`), rather than throwing null pointer exceptions or empty database errors.

---
*EnerVision Graduation Project — Data Storage Documentation*
