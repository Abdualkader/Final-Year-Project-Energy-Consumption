# EnerVision — Energy Data Management Module Specification (Week 7)

## 1. Module Overview

The **Energy Data Management Module** serves as the operational center for historical building electricity observations within EnerVision. It bridges the clean presentation layer ([`frontend/pages/energy-data.html`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/frontend/pages/energy-data.html)) with the native PHP PDO data services and MySQL InnoDB database.

### Core Capabilities:
1. **Historical Records Exploration:** High-density, accessible tabular display of 24 monthly baseline records from the BDG2 dataset (`Hog_office_Betsy`).
2. **Instant Multi-Filter Pipeline:** Client-side and server-side filtering by calendar year, calendar month, free-text search (month name, year, consumption, date), and chronological sort ordering.
3. **Interactive Inspection:** Detailed modal view exposing all 11 observation attributes for any monthly record.
4. **Manual Record Creation (Add Modal):** Validated creation of new monthly electricity observations with client and server duplicate checking.
5. **Record Modification (Edit Modal):** In-place editing of historical records with locked architectural identifiers (`building_id`, `meter_id`) and prepared statements.
6. **Safe Deletion:** Controlled record deletion protected by an explicit confirmation dialog.
7. **CSV Batch Ingestion:** Secure drag-and-drop CSV file upload with transactional safety and full audit reporting.

---

## 2. User Interface Architecture

```
+-----------------------------------------------------------------------------------+
|  Top Navbar: Page Title | Building Badge: Hog_office_Betsy | API Health Badge     |
+-----------------------------------------------------------------------------------+
|  Intro Toolbar:                                                                   |
|    Heading & Description            [+ Add Record]    [Filetype-CSV Import CSV]   |
+-----------------------------------------------------------------------------------+
|  Filter Bar Card:                                                                 |
|    [ Search... ]   [ Year: All/2016/2017 ]   [ Month: All/1-12 ]   [ Sort ] [Reset]|
+-----------------------------------------------------------------------------------+
|  Data Table Card:                                                                 |
|    Showing 1-10 of 24 records                                                     |
|    +-----+---------------+------------+---------------+----------+--------------+ |
|    | ID  | Billing Month | Date       | Total kWh     | Peak kW  | Actions      | |
|    +-----+---------------+------------+---------------+----------+--------------+ |
|    | #1  | January 2016  | 2016-01-01 | 229,489.65    | 556.69   | [View][Edit] | |
|    |     |               |            |               |          | [Delete]     | |
|    +-----+---------------+------------+---------------+----------+--------------+ |
|    [ Pagination: « 1 2 3 » ]                                                      |
+-----------------------------------------------------------------------------------+
```

### Table Layout & Data Mapping

| Table Column | Database Field | Formatting / Utility |
|---|---|---|
| **ID** | `energy_data.id` | Badge: `#<id>` |
| **Billing Month** | `month`, `year` | Formatted English Month (e.g., `January 2016`) |
| **Canonical Date** | `record_date` | ISO Date `YYYY-MM-01` |
| **Monthly Total (kWh)** | `consumption_kwh` | Formatted float with comma separators + `kWh` |
| **Mean Hourly Load** | `mean_hourly_kwh` | Formatted float + `kW` |
| **Peak Demand** | `peak_demand_kwh` | Formatted float + `kW` |
| **Observation Hours** | `hours_count` | Integer + `hrs` (Default: days in month * 24) |
| **Actions** | N/A | Group: `[View (Eye)]`, `[Edit (Pencil)]`, `[Delete (Trash)]` |

---

## 3. CRUD Operations Specification

### 3.1 Create (Manual Add Record)
- **Modal:** `#addRecordModal`
- **Controller Action:** `EnergyDataController.submitAddRecord()`
- **Backend API:** `POST /backend/api/energy/create.php`
- **Validation:**
  - `year`: required, integer between 2000 and 2100.
  - `month`: required, integer between 1 and 12.
  - `consumption_kwh`: required, numeric, >= 0.0, <= 10,000,000.0.
  - Optional metrics: `mean_hourly_kwh`, `peak_demand_kwh`, `min_hourly_kwh`, `std_hourly_kwh`, `hours_count`.
- **Duplicate Protection:** Evaluates `(building_id, meter_id, year, month)` against the MySQL unique key before insertion. Rejects duplicates with HTTP status 422.

### 3.2 Read (View Details)
- **Modal:** `#recordDetailModal`
- **Controller Action:** `EnergyDataController.openDetailModal(id)`
- **Backend API:** `GET /backend/api/energy/get.php?id={id}`
- **Presentation:** Displays all 11 stored fields in an organized 2-column grid with a prominent total consumption highlight box.

### 3.3 Update (Edit Record)
- **Modal:** `#editRecordModal`
- **Controller Action:** `EnergyDataController.openEditModal(id)` -> `submitEditRecord()`
- **Backend API:** `POST /backend/api/energy/update.php`
- **Safety Constraints:**
  - `id` is validated as a positive integer.
  - `building_id` and `meter_id` are locked to prevent cross-building corruption.
  - If `year` or `month` are modified, checks whether the new date tuple collides with an existing record.
  - Executes via prepared statement:
    ```sql
    UPDATE energy_data SET
        consumption_kwh = :consumption_kwh,
        mean_hourly_kwh = :mean_hourly_kwh,
        peak_demand_kwh = :peak_demand_kwh,
        ...
    WHERE id = :id
    ```

### 3.4 Delete (Safe Deletion)
- **Modal:** `#deleteConfirmModal`
- **Controller Action:** `EnergyDataController.openDeleteModal(id)` -> `submitDeleteRecord()`
- **Backend API:** `POST /backend/api/energy/delete.php`
- **Safety Controls:**
  - Explicit confirmation modal displays the exact target record (ID, billing period, consumption).
  - Deletion cannot be triggered accidentally by a single click.
  - Executed via native prepared statement:
    ```sql
    DELETE FROM energy_data WHERE id = :id
    ```
  - Upon successful deletion, the UI immediately updates the client cache, refreshes the table, recalculates pagination, and displays a temporary notification alert.

---

## 4. State Management & Filtering Logic

`EnergyDataController` maintains state in memory:
```javascript
state: {
  records: [],           // All records fetched from /api/energy/index.php
  filteredRecords: [],   // Records matching current search, filters, and sort
  currentPage: 1,        // Active pagination page
  pageSize: 10,          // Rows per page
  filters: {
    year: '',
    month: '',
    search: '',
    sort: 'asc'
  },
  selectedCsvFile: null  // Staged CSV file for import
}
```

When any filter changes, `applyFilters()` executes synchronously:
1. Filters by exact `year` match if selected.
2. Filters by exact `month` match if selected.
3. Performs case-insensitive multi-field search across month name, year string, consumption number, and canonical date string.
4. Applies date-based sorting (`ASC` or `DESC`).
5. Resets pagination to page 1 and renders the visible slice of 10 items.
6. Toggles `#energyEmptyState` if zero records match.
