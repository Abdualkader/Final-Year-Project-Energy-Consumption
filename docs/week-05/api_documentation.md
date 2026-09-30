# EnerVision — API Endpoint Documentation

> **Base URL:** `http://localhost/enervision/backend/api/`  
> **Content-Type:** `application/json; charset=UTF-8`  
> **Protocol:** HTTP/1.1  
> **Encoding:** UTF-8  

---

## 1. Response Structure

All endpoints return uniform JSON envelopes.

### Success Response Format (HTTP 200 / 201)
```json
{
  "success": true,
  "message": "Human-readable confirmation message.",
  "data": { ... }
}
```

### Error Response Format (HTTP 400 / 401 / 403 / 404 / 422 / 500)
```json
{
  "success": false,
  "message": "Human-readable error summary.",
  "errors": {
    "field_name": "Specific error description."
  }
}
```

---

## 2. Energy Data Endpoints

### 2.1 List Records & Statistical Summary
* **Endpoint:** `GET /energy/index.php`
* **Description:** Retrieves historical energy records, filtered views, or statistical summaries.

#### Query Parameters:
| Parameter | Type | Required | Default | Description |
| :--- | :--- | :---: | :--- | :--- |
| `summary` | Boolean | No | `false` | If `1` or `true`, returns summary statistics instead of list |
| `year` | Integer | No | `null` | Filter by specific calendar year (e.g. `2016`) |
| `month` | Integer | No | `null` | Filter by calendar month (`1` to `12`) |
| `start_date` | Date (`YYYY-MM-DD`) | No | `null` | Start date for custom range filter (requires `end_date`) |
| `end_date` | Date (`YYYY-MM-DD`) | No | `null` | End date for custom range filter (requires `start_date`) |
| `start_year` | Integer | No | `null` | Start year for year range filter (requires `end_year`) |
| `end_year` | Integer | No | `null` | End year for year range filter (requires `start_year`) |
| `sort` | String | No | `'asc'` | Chronological sorting: `'asc'` or `'desc'` |
| `building_id`| String | No | `'Hog_office_Betsy'` | Target building identifier |

#### Example 1: Get Summary Metrics
`GET /energy/index.php?summary=1`

Response (HTTP 200 OK):
```json
{
  "success": true,
  "message": "Energy consumption summary metrics retrieved successfully.",
  "data": {
    "total_records": 24,
    "total_consumption_kwh": 11475365.26,
    "avg_consumption_kwh": 478140.22,
    "min_consumption_kwh": 202201.65,
    "max_consumption_kwh": 1002230.32,
    "highest_peak_demand_kw": 2522.58,
    "earliest_date": "2016-01-01",
    "latest_date": "2017-12-01",
    "building_id": "Hog_office_Betsy",
    "year_filter": null
  }
}
```

#### Example 2: Filter by Year
`GET /energy/index.php?year=2016`

Response (HTTP 200 OK):
```json
{
  "success": true,
  "message": "Found 12 records for year 2016.",
  "data": [
    {
      "id": 1,
      "building_id": "Hog_office_Betsy",
      "meter_id": "electricity",
      "record_date": "2016-01-01",
      "month": 1,
      "year": 2016,
      "consumption_kwh": "239459.180",
      "mean_hourly_kwh": "321.854",
      "peak_demand_kwh": "1005.100",
      "min_hourly_kwh": "112.400",
      "std_hourly_kwh": "145.200",
      "hours_count": 744,
      "time_index": 1,
      "created_at": "2026-10-01 01:56:24"
    }
  ]
}
```

---

### 2.2 Get Single Record by ID
* **Endpoint:** `GET /energy/get.php?id={id}`
* **Description:** Retrieves a single energy observation record by its primary key.

#### Example Request:
`GET /energy/get.php?id=1`

Response (HTTP 200 OK):
```json
{
  "success": true,
  "message": "Energy record retrieved successfully.",
  "data": {
    "id": 1,
    "building_id": "Hog_office_Betsy",
    "meter_id": "electricity",
    "record_date": "2016-01-01",
    "month": 1,
    "year": 2016,
    "consumption_kwh": 239459.18,
    "mean_hourly_kwh": 321.854,
    "peak_demand_kwh": 1005.1,
    "min_hourly_kwh": 112.4,
    "std_hourly_kwh": 145.2,
    "hours_count": 744,
    "time_index": 1,
    "created_at": "2026-10-01 01:56:24"
  }
}
```

#### Example Error (Non-Existent Record):
`GET /energy/get.php?id=999999` (HTTP 404 Not Found):
```json
{
  "success": false,
  "message": "Energy record with ID 999999 not found.",
  "errors": {
    "id": "Record not found."
  }
}
```

---

### 2.3 Create Energy Record
* **Endpoint:** `POST /energy/create.php`
* **Description:** Creates a new monthly energy consumption observation.
* **Payload:** JSON or Form Encoded (`application/json`)

#### Request Body Fields:
| Field | Type | Required | Description |
| :--- | :--- | :---: | :--- |
| `year` | Integer | **Yes** | Calendar year (e.g., `2018`) |
| `month` | Integer | **Yes** | Calendar month (`1` to `12`) |
| `consumption_kwh` | Float | **Yes** | Total monthly consumption in kWh ($\ge 0$) |
| `building_id` | String | No | Target building (defaults to `Hog_office_Betsy`) |
| `meter_id` | String | No | Utility meter (defaults to `electricity`) |
| `mean_hourly_kwh` | Float | No | Computed automatically if omitted |
| `peak_demand_kwh` | Float | No | Peak electrical load in kW |
| `hours_count` | Integer | No | Computed automatically based on calendar days if omitted |
| `time_index` | Integer | No | Computed automatically if omitted |

#### Example Request:
```json
POST /energy/create.php
{
  "building_id": "Hog_office_Betsy",
  "meter_id": "electricity",
  "year": 2018,
  "month": 1,
  "consumption_kwh": 450000.00,
  "peak_demand_kwh": 950.00
}
```

Response (HTTP 201 Created):
```json
{
  "success": true,
  "message": "Energy record for 2018-01 created successfully.",
  "data": {
    "id": 25,
    "building_id": "Hog_office_Betsy",
    "meter_id": "electricity",
    "record_date": "2018-01-01",
    "month": 1,
    "year": 2018,
    "consumption_kwh": 450000,
    "mean_hourly_kwh": 604.839,
    "peak_demand_kwh": 950,
    "min_hourly_kwh": null,
    "std_hourly_kwh": null,
    "hours_count": 744,
    "time_index": 25,
    "created_at": "2026-10-01 02:11:00"
  }
}
```

#### Example Error (Duplicate Observation):
`POST /energy/create.php` with existing year and month (HTTP 422 Unprocessable Entity):
```json
{
  "success": false,
  "message": "An energy record for building 'Hog_office_Betsy', meter 'electricity', year 2016, and month 1 already exists.",
  "errors": {
    "validation": "An energy record for building 'Hog_office_Betsy', meter 'electricity', year 2016, and month 1 already exists."
  }
}
```

---

### 2.4 Update Energy Record
* **Endpoint:** `POST` or `PUT /energy/update.php`
* **Description:** Modifies existing record attributes by ID.

#### Request Body Fields:
| Field | Type | Required | Description |
| :--- | :--- | :---: | :--- |
| `id` | Integer | **Yes** | Record primary key to update |
| `consumption_kwh` | Float | No | Updated monthly consumption |
| `peak_demand_kwh` | Float | No | Updated peak demand load |
| `year` | Integer | No | Updated calendar year |
| `month` | Integer | No | Updated calendar month |

#### Example Request:
```json
POST /energy/update.php
{
  "id": 25,
  "consumption_kwh": 465000.75,
  "peak_demand_kwh": 980.50
}
```

Response (HTTP 200 OK):
```json
{
  "success": true,
  "message": "Energy record with ID 25 updated successfully.",
  "data": {
    "id": 25,
    "consumption_kwh": 465000.75,
    "peak_demand_kwh": 980.50,
    ...
  }
}
```

---

### 2.5 Delete Energy Record
* **Endpoint:** `POST` or `DELETE /energy/delete.php`
* **Description:** Deletes a record by ID.

#### Request Body:
```json
POST /energy/delete.php
{
  "id": 25
}
```

Response (HTTP 200 OK):
```json
{
  "success": true,
  "message": "Energy record with ID 25 deleted successfully.",
  "data": {
    "deleted_id": 25
  }
}
```

---

## 3. User Endpoints

### 3.1 Get User(s)
* **Endpoint:** `GET /users/get.php`
* **Description:** Retrieves all registered users or filters by email / ID. Sensitive password hashes are automatically masked from all outputs.

#### Query Parameters:
* `email`: (Optional) Lookup specific user by email.
* `id`: (Optional) Lookup specific user by ID.

#### Example Response (HTTP 200 OK):
```json
{
  "success": true,
  "message": "Retrieved 2 users.",
  "data": [
    {
      "id": 1,
      "name": "System Administrator",
      "email": "admin@enervision.local",
      "role": "admin",
      "created_at": "2026-10-01 01:56:23",
      "updated_at": "2026-10-01 01:56:23"
    },
    {
      "id": 2,
      "name": "Energy Analyst",
      "email": "analyst@enervision.local",
      "role": "user",
      "created_at": "2026-10-01 01:56:23",
      "updated_at": "2026-10-01 01:56:23"
    }
  ]
}
```

---

### 3.2 Create User
* **Endpoint:** `POST /users/create.php`
* **Description:** Registers a new user with BCrypt password hashing.

#### Request Body:
```json
{
  "name": "Sarah Connor",
  "email": "sarah@enervision.local",
  "password": "SecurePassword2026!",
  "role": "user"
}
```

Response (HTTP 201 Created):
```json
{
  "success": true,
  "message": "User 'sarah@enervision.local' registered successfully.",
  "data": {
    "id": 3,
    "name": "Sarah Connor",
    "email": "sarah@enervision.local",
    "role": "user",
    "created_at": "2026-10-01 02:11:30"
  }
}
```

---

## 4. Prediction Endpoints

### 4.1 Get Predictions
* **Endpoint:** `GET /predictions/index.php`
* **Query Parameters:** `year` (optional), `building_id` (optional).
* **Response:** Returns list of ML predictions stored in the database.

### 4.2 Save Model Prediction
* **Endpoint:** `POST /predictions/index.php`
* **Payload:**
```json
{
  "building_id": "Hog_office_Betsy",
  "meter_id": "electricity",
  "prediction_year": 2018,
  "prediction_month": 1,
  "predicted_consumption_kwh": 482500.00,
  "model_name": "RandomForestRegressor",
  "model_version": "v1.0.0",
  "notes": "Preliminary monthly forecast"
}
```
* **Response (HTTP 201 Created):** Returns created prediction model object.
