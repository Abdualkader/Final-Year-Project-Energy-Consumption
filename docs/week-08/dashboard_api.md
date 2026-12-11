# EnerVision — Backend Dashboard API Documentation (Week 8)

## 1. Overview & Endpoint Contract

To minimize frontend round-trips and optimize rendering performance, Week 8 introduces a specialized dashboard analytics endpoint:

**`GET /backend/api/dashboard/index.php`**

This endpoint returns a consolidated JSON payload containing pre-aggregated statistical metrics, chronological timeline coordinates, multi-year comparison matrices, available years, and filtered observation records.

---

## 2. Request Specification

### Method & URL
`GET /backend/api/dashboard/index.php`

### Supported Query Parameters

| Parameter | Type | Required | Description | Example |
|---|---|---|---|---|
| `year` | Integer | No | Filters analytics to a specific calendar year. Must be between 2000 and 2100. | `2016` |
| `start_date` | String (YYYY-MM-DD) | No* | Start of custom date range. (*Must be accompanied by `end_date`). | `2016-01-01` |
| `end_date` | String (YYYY-MM-DD) | No* | End of custom date range. (*Must be accompanied by `start_date`). | `2016-06-01` |
| `building_id` | String | No | Target building identifier (defaults to `Hog_office_Betsy`). | `Hog_office_Betsy` |
| `meter_id` | String | No | Target utility meter identifier (defaults to `electricity`). | `electricity` |

---

## 3. Success Response (`HTTP 200 OK`)

```json
{
  "success": true,
  "message": "Dashboard analytics retrieved successfully (24 records).",
  "data": {
    "summary": {
      "total_records": 24,
      "total_consumption_kwh": 11475365.26,
      "avg_consumption_kwh": 478140.22,
      "min_consumption_kwh": 202201.65,
      "min_record": {
        "id": 24,
        "month": 12,
        "year": 2017,
        "month_label": "Dec 2017",
        "record_date": "2017-12-01",
        "consumption_kwh": 202201.65
      },
      "max_consumption_kwh": 1002230.32,
      "max_record": {
        "id": 7,
        "month": 7,
        "year": 2016,
        "month_label": "Jul 2016",
        "record_date": "2016-07-01",
        "consumption_kwh": 1002230.32
      },
      "highest_peak_demand_kw": 2522.58,
      "earliest_date": "2016-01-01",
      "latest_date": "2017-12-01",
      "yoy_change_percentage": -7.76,
      "building_id": "Hog_office_Betsy",
      "meter_id": "electricity",
      "year_filter": null,
      "start_date": null,
      "end_date": null
    },
    "timeline": [
      {
        "id": 1,
        "record_date": "2016-01-01",
        "month": 1,
        "year": 2016,
        "month_label": "Jan 2016",
        "consumption_kwh": 240401.76,
        "mean_hourly_kwh": 323.121,
        "peak_demand_kwh": 1412.3
      }
    ],
    "monthly_comparison": {
      "months": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
      "years": [2016, 2017],
      "datasets": {
        "2016": [240401.76, 252110.15, 290145.67, 305120.44, 510200.12, 912340.55, 1002230.32, 985400.18, 620400.33, 395120.45, 245100.22, 210730.67],
        "2017": [242150.3, 248900.22, 285400.5, 312000.18, 498700.35, 875200.4, 965400.12, 940120.65, 595100.25, 362400.15, 238491.22, 202201.65]
      }
    },
    "available_years": [2016, 2017],
    "records": [
      {
        "id": 1,
        "building_id": "Hog_office_Betsy",
        "meter_id": "electricity",
        "record_date": "2016-01-01",
        "month": 1,
        "year": 2016,
        "consumption_kwh": "240401.760",
        "mean_hourly_kwh": "323.121",
        "peak_demand_kwh": "1412.300",
        "min_hourly_kwh": "180.200",
        "std_hourly_kwh": "125.400",
        "hours_count": 744,
        "time_index": 1
      }
    ]
  }
}
```

---

## 4. Error Responses

### 4.1 Validation Failure (`HTTP 422 Unprocessable Entity`)
Returned when filter parameters violate format or logic constraints.

```json
{
  "success": false,
  "message": "Invalid dashboard filter parameters.",
  "errors": {
    "date_range": "start_date cannot be later than end_date."
  }
}
```

### 4.2 Incomplete Date Range (`HTTP 422 Unprocessable Entity`)
```json
{
  "success": false,
  "message": "Invalid dashboard filter parameters.",
  "errors": {
    "date_range": "Both start_date and end_date are required for range filtering."
  }
}
```

---

## 5. Security & Query Optimization

1. **Prepared SQL Statements:** All queries use parameter binding (`:building_id`, `:meter_id`, `:year`, `:start_date`, `:end_date`).
2. **Indexed Lookups:** The query leverages the composite database indexes on `(building_id, meter_id, year, month)` and `(building_id, record_date)`.
3. **Column Projection:** Only essential numerical and temporal columns are loaded, eliminating unnecessary database overhead.
