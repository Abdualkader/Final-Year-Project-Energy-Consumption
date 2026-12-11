# EnerVision — Validation Rules & Constraints Specification (Week 7)

## 1. Field Validation Matrix

Every monthly energy consumption observation—whether submitted manually via form or parsed from CSV—is validated against the following schema rules:

| Attribute | Data Type | Constraint / Rule | Required? | Default / Fallback |
|---|---|---|---|---|
| `building_id` | `VARCHAR(100)` | Must match project building identifier: `Hog_office_Betsy` | Optional | `DEFAULT_BUILDING_ID` (`Hog_office_Betsy`) |
| `meter_id` | `VARCHAR(50)` | Must match primary meter: `electricity` | Optional | `DEFAULT_METER_ID` (`electricity`) |
| `year` | `SMALLINT UNSIGNED` | Integer between `2000` and `2100` | Required | Extracted from `date` if present |
| `month` | `TINYINT UNSIGNED` | Integer between `1` and `12`, or valid month name (e.g. `January` -> `1`) | Required | Extracted from `date` if present |
| `record_date` | `DATE` | Must match ISO format `YYYY-MM-DD` | Required | Synthesized as `sprintf('%04d-%02d-01', year, month)` |
| `consumption_kwh` | `DECIMAL(14,3)` | Numeric, `>= 0.0`, `<= 10000000.0` (10M kWh ceiling) | **Required** | None (Rejects empty / non-numeric) |
| `mean_hourly_kwh` | `DECIMAL(10,3)` | Numeric, `>= 0.0`, `<= 100000.0` | Optional | Calculated: `consumption_kwh / hours_count` |
| `peak_demand_kwh` | `DECIMAL(10,3)` | Numeric, `>= 0.0`, `<= 100000.0` | Optional | `NULL` |
| `min_hourly_kwh` | `DECIMAL(10,3)` | Numeric, `>= 0.0`, `<= 100000.0` | Optional | `NULL` |
| `std_hourly_kwh` | `DECIMAL(10,3)` | Numeric, `>= 0.0`, `<= 100000.0` | Optional | `NULL` |
| `hours_count` | `SMALLINT UNSIGNED` | Integer between `1` and `744` (31 days * 24h) | Optional | Calculated based on calendar days in month * 24 |
| `time_index` | `TINYINT UNSIGNED` | Integer `>= 1` | Optional | Calculated: `max(1, (year - 2016) * 12 + month)` |

---

## 2. Relational & Business Integrity Constraints

### 2.1 Composite Unique Key Constraint
In MySQL, the `energy_data` table enforces:
```sql
UNIQUE KEY `unique_building_meter_year_month` (`building_id`, `meter_id`, `year`, `month`)
```
- **Rule:** There can never be two records for the same building, same meter, same calendar year, and same month.
- **Handling in CsvImportService:**
  1. **In-Batch Duplicate Check:** A hash map `$seenInBatch` tracks `building_id|meter_id|year|month`. Multiple occurrences within the same CSV file are flagged as duplicates before querying the database.
  2. **Database Collision Check:** A pre-loaded lookup dictionary checks against existing records in `energy_data`.
  3. **Duplicate Rejection:** Duplicates are flagged with exact line numbers and conflict IDs, preventing duplicate key SQL exceptions.

### 2.2 Physical Consumption Feasibility Rules
- Negative energy consumption (`< 0.0 kWh`) is physically impossible for standard commercial meters without active solar/PV generation and is strictly rejected.
- Values exceeding 10,000,000 kWh per month are rejected as extreme statistical anomalies or data entry errors (Betsy's maximum historical consumption was 1,002,230.32 kWh in July 2016).

---

## 3. CSV File Upload Validation Rules

| Check | Specification | Rejection Status |
|---|---|---|
| **Upload Status** | `$_FILES['file']['error'] === UPLOAD_ERR_OK` | 422 Unprocessable Entity |
| **File Extension** | `pathinfo($name, PATHINFO_EXTENSION) === 'csv'` | 422 Unprocessable Entity |
| **MIME Type** | Whitelist: `text/csv`, `text/plain`, `application/csv`, etc. | 422 Unprocessable Entity |
| **Max File Size** | `<= 5,242,880 bytes` (5 MB) | 422 Unprocessable Entity |
| **Empty File** | File size `> 0` and non-empty header | 422 Unprocessable Entity |
| **Header Row** | Must contain `consumption_kwh` and (`year` + `month` or `date`) | 422 Unprocessable Entity |

---

## 4. API Error Response Schema

When validation fails, endpoints return standard JSON responses with descriptive error details:

```json
{
  "success": false,
  "message": "Validation failed.",
  "errors": {
    "consumption_kwh": "The consumption value cannot be negative.",
    "month": "The month must be an integer between 1 and 12."
  },
  "timestamp": "2026-10-18T23:55:00+00:00"
}
```
