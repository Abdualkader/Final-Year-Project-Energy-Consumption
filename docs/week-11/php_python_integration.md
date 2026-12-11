# EnerVision — PHP–Python Bridge Integration (Week 11)

> **Document:** `docs/week-11/php_python_integration.md`  
> **Bridge Class:** `backend/services/PythonPredictionBridge.php`  
> **Target Subprocess:** `ml/prediction/predict.py`  
> **Architecture Layer:** Application Layer (Inter-Process Communication Bridge)  

---

## 1. Architectural Design & Communication Mechanism

In accordance with the EnerVision Three-Layer Monolith architecture, the PHP application layer integrates with the Python scientific machine learning module via a **controlled local subprocess execution bridge**.

```
┌────────────────────────────────────────────────────────┐
│                   PHP APPLICATION LAYER                │
│                                                        │
│  [API Controller]  ──►  [PredictionService]           │
│                                │                       │
│                                ▼                       │
│                   [PythonPredictionBridge]             │
└───────────────────────────────┬────────────────────────┘
                                │ proc_open()
                                │ STDIN: Request JSON
                                ▼
┌────────────────────────────────────────────────────────┐
│                   PYTHON ML MODULE                     │
│                                                        │
│  predict.py  ──► EnergyPredictor                       │
│               ──► candidate_pipeline_v2.joblib         │
│               ──► candidate_model_v2.joblib            │
│               ──► candidate_metadata_v2.json           │
└───────────────────────────────┬────────────────────────┘
                                │ STDOUT: Response JSON
                                │ STDERR: Diagnostic logs
                                ▼
┌────────────────────────────────────────────────────────┐
│                   PHP PERSISTENCE LAYER                │
│                                                        │
│  [PredictionService]  ──►  MySQL 'predictions' table   │
│  (Idempotent Upsert)                                   │
└────────────────────────────────────────────────────────┘
```

---

## 2. Security Safeguards & Shell Injection Immunity

### 2.1 STDIN Payload Streaming
Traditional command-line integrations that interpolate arguments into shell strings (e.g. `exec("python predict.py --year $year")`) are vulnerable to shell injection and command-length limitations on Windows systems.

**EnerVision eliminates this attack surface by streaming the request parameters as structured JSON over standard input (STDIN):**
1. Request payload is encoded in PHP into a sanitized JSON string.
2. `proc_open` opens a bidirectional pipe descriptor table:
   - `0 => ['pipe', 'r']` (STDIN pipe)
   - `1 => ['pipe', 'w']` (STDOUT pipe)
   - `2 => ['pipe', 'w']` (STDERR pipe)
3. JSON is written directly to the process STDIN stream and closed immediately.
4. Python reads and parses the JSON from `sys.stdin`.

### 2.2 Strict Pre-Execution Validation
Before any subprocess is spawned, `PythonPredictionBridge` enforces rigid domain constraints:
- `year`: Must be integer between 2000 and 2100.
- `month`: Must be integer between 1 and 12.
- `periods`: Must be integer between 1 and 12.
- `building_id`: Sanitized string, maximum 100 characters.
- `meter_id`: Sanitized string, maximum 50 characters.

If any parameter violates constraints, an `InvalidArgumentException` is raised immediately, preventing unnecessary process spawning.

### 2.3 Path Concealing & Error Sanitization
To prevent information leakage:
- Client-facing API responses **never** expose internal server directory paths (e.g. `C:\xampp\...` or `D:\StudentsKSAProjects\...`).
- Internal file paths and Python tracebacks are captured via the `STDERR` pipe and logged privately to PHP's server `error_log`.
- Clients receive clean, structured error descriptions with domain-specific error codes (e.g. `MONTH_OUT_OF_RANGE`, `UNSUPPORTED_FORECAST_HORIZON`, `MISSING_MODEL_ARTIFACT`).

---

## 3. Configuration & Environment Settings

The bridge is configured via constants in `backend/config/app.php`:

```php
// Python Executable Path (prioritizes environment variable with fallback to PATH)
if (!defined('PYTHON_PATH')) {
    define('PYTHON_PATH', getenv('PYTHON_PATH') ?: (getenv('PYTHON_EXE') ?: 'python'));
}

// Absolute Path to ML Prediction Script
if (!defined('ML_PREDICTION_SCRIPT')) {
    $script = realpath(__DIR__ . '/../../ml/prediction/predict.py');
    define('ML_PREDICTION_SCRIPT', $script ?: (__DIR__ . '/../../ml/prediction/predict.py'));
}

// Maximum Supported Multi-Month Forecast Horizon
if (!defined('ML_MAX_HORIZON_MONTHS')) {
    define('ML_MAX_HORIZON_MONTHS', 12);
}
```

### Environment Variable Overrides
In environments where Python is installed in a specific virtual environment or non-standard directory:
- `set PYTHON_PATH=C:\path\to\venv\Scripts\python.exe` (Windows CMD)
- `$env:PYTHON_PATH="C:\path\to\venv\Scripts\python.exe"` (PowerShell)

---

## 4. Subprocess Execution Lifecycle & Error Handling

```php
$process = @proc_open($cmd, $descriptors, $pipes, $cwd);
if (!is_resource($process)) {
    throw new PredictionExecutionException('Failed to launch Python prediction service.', 'PROCESS_SPAWN_FAILED');
}

// 1. Send JSON payload
fwrite($pipes[0], $jsonInput);
fclose($pipes[0]);

// 2. Read outputs
$stdout = stream_get_contents($pipes[1]);
fclose($pipes[1]);
$stderr = stream_get_contents($pipes[2]);
fclose($pipes[2]);

// 3. Inspect exit code
$exitCode = proc_close($process);
if ($exitCode !== 0) {
    // Parse structured JSON error from Python if present, otherwise log stderr
    ...
}
```

### Exit Code Handling

| Exit Code | Classification | Action Taken | Client Response |
| :---: | :--- | :--- | :--- |
| **`0`** | Success | Parses STDOUT JSON; returns prediction records to caller. | HTTP 201 Created |
| **`1`** | Domain Validation Error | Extracts `error_code` and `message` from STDOUT JSON. | HTTP 422 / 500 with clean code |
| **`2`** | Fatal Environment / File Error | Logs unhandled exception from STDERR to system error log. | HTTP 500 Internal Error |

---

## 5. Performance Benchmarks

Execution performance was measured on the local development environment:
- Subprocess spawn, deserialization, feature extraction, inference, and JSON roundtrip: **~250 ms to ~350 ms**.
- Memory footprint: Minimal; Python process terminates immediately after emitting predictions, avoiding persistent memory leaks.

---
*EnerVision Graduation Project — System Integration Documentation*
