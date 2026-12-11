# EnerVision — CSV Energy Data Ingestion Pipeline (Week 7)

## 1. Pipeline Overview

The **CSV Energy Data Ingestion Pipeline** provides a reliable mechanism to bulk load historical monthly electricity records into the MySQL database. It is implemented in:
- **Backend Service:** [`backend/services/CsvImportService.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/services/CsvImportService.php)
- **API Endpoint:** [`backend/api/energy/import.php`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/backend/api/energy/import.php)
- **Frontend Controller & UI:** [`frontend/js/energy-data.js`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/frontend/js/energy-data.js) & `#importCsvModal`

---

## 2. Security & File Upload Controls

Uploading files to web servers is a major attack vector if not properly contained. EnerVision implements multi-layer upload defenses:

| Defense Layer | Mechanism | Implementation Detail |
|---|---|---|
| **File Extension Whitelist** | Client & Server inspection | Strict case-insensitive check: only `.csv` is permitted. Rejects `.php`, `.exe`, `.sh`, `.txt`, etc. |
| **MIME Type Inspection** | `finfo_file` & `mime_content_type` | Validates that detected MIME belongs to `['text/csv', 'text/plain', 'application/csv', 'text/comma-separated-values', 'application/vnd.ms-excel', 'text/x-csv', 'application/octet-stream']`. |
| **File Size Limit** | Server guard | Maximum file size constrained to **5 MB** (5,242,880 bytes). |
| **No File Execution** | Ephemeral Stream Reading | Uploaded files are processed directly from PHP's secure temporary directory (`$_FILES['file']['tmp_name']`) via `fopen()` read-only mode and discarded. They are never moved to a public or executable folder. |
| **SQL Injection Prevention** | Prepared Statements | Every row insert uses parameterized SQL prepared statements. |
| **Raw Data Isolation** | Immutable Storage | Uploaded files never write to or overwrite files in `data/raw/` or `data/processed/`. |

---

## 3. CSV Ingestion Architecture

```mermaid
flowchart TD
    A[User Selects CSV File] --> B[Client-Side Extension & Size Check]
    B --> C[POST /api/energy/import.php]
    C --> D[MIME & Extension Security Validation]
    D --> E[Read Header Row & Strip UTF-8 BOM]
    E --> F{Required Columns Present?}
    F -->|No| G[Throw 422: Missing Required Headers]
    F -->|Yes| H[Loop Rows]
    H --> I{Empty Row?}
    I -->|Yes| J[Increment empty_rows counter]
    I -->|No| K[Validate Row Data Types & Bounds]
    K --> L{In-Batch Duplicate?}
    L -->|Yes| M[Log Duplicate Error]
    L -->|No| N{Database Collision?}
    N -->|Yes| M
    N -->|No| O[Stage Valid Record]
    M --> P{More Rows?}
    O --> P
    J --> P
    P -->|Yes| H
    P -->|No| Q{Transaction Strategy}
    Q -->|All-or-Nothing| R{Any Errors Found?}
    R -->|Yes| S[Rollback Transaction: 0 Rows Inserted]
    R -->|No| T[Commit All Valid Records]
    Q -->|Skip-Invalid| U[Commit Valid Records + Report Errors]
    S --> V[Return JSON Audit Summary]
    T --> V
    U --> V
```

---

## 4. Column Header Resolution

`CsvImportService` cleans headers by stripping UTF-8 Byte Order Marks (BOM), trimming whitespace, lowercasing, and replacing hyphens and spaces with underscores.

### Supported Header Aliases:
- **Consumption:** `consumption_kwh`, `consumption`
- **Calendar Year:** `year`
- **Calendar Month:** `month`
- **Date:** `date`, `record_date`
- **Building:** `building_id` (Defaults to `Hog_office_Betsy` if omitted)
- **Meter:** `meter_id` (Defaults to `electricity` if omitted)
- **Mean Hourly Load:** `mean_hourly_kwh`, `mean_hourly`
- **Peak Demand:** `peak_demand_kwh`, `peak_demand`, `peak_kw`
- **Minimum Load:** `min_hourly_kwh`, `min_hourly`
- **Standard Deviation:** `std_hourly_kwh`, `std_hourly`
- **Hours:** `hours_count`, `hours`
- **Time Index:** `time_index`

---

## 5. Transaction Safety Strategies

EnerVision supports two configurable transaction modes:

### Mode 1: All-or-Nothing (`all_or_nothing`) — Default & Recommended
- **Behavior:** The entire batch is evaluated before committing. If **any** row has an invalid data type, out-of-range value, in-file duplicate, or database duplicate collision, the transaction is rejected and zero rows are inserted.
- **Guarantee:** Complete database atomicity and prevention of partial or corrupted datasets.

### Mode 2: Skip Invalid & Duplicates (`skip_invalid`)
- **Behavior:** All valid records are inserted in a single PDO transaction. Rows containing validation errors or duplicate conflicts are skipped and detailed in the audit summary.
- **Guarantee:** Maximizes ingestion throughput while preserving data integrity.

---

## 6. Audit Summary Output Format

The API returns a structured audit report for both successful and rejected imports:

```json
{
  "success": true,
  "status": "completed",
  "mode": "all_or_nothing",
  "filename": "monthly_energy_import.csv",
  "total_rows_read": 3,
  "valid_rows": 3,
  "imported_rows": 3,
  "invalid_rows": 0,
  "duplicate_rows": 0,
  "empty_rows": 0,
  "errors": [],
  "imported_ids": [25, 26, 27],
  "message": "Successfully imported all 3 energy consumption records into the database."
}
```

In the event of errors, the `errors` array provides line-by-line diagnostics:
```json
{
  "errors": [
    {
      "row": 3,
      "field": "consumption_kwh",
      "message": "Consumption 'text_val' must be a numeric value.",
      "raw": "2019, 5, text_val"
    },
    {
      "row": 4,
      "field": "duplicate",
      "message": "Record already exists in database for Hog_office_Betsy / electricity in 2016-01 (DB ID: #1).",
      "raw": "2016, 1, 229489.648"
    }
  ]
}
```

---

## 7. Sample CSV Template

Users can download the standard CSV template directly from the interface:

```csv
year,month,consumption_kwh,mean_hourly_kwh,peak_demand_kwh,hours_count
2018,1,235000.500,315.861,540.250,744
2018,2,228400.120,339.881,670.100,672
2018,3,275000.000,369.624,750.500,744
```
