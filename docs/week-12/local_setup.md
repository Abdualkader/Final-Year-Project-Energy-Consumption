# EnerVision — Local Setup & Deployment Guide (Week 12)

> **Document:** `docs/week-12/local_setup.md`  
> **System Name:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Target Environment:** Local Workstation (Windows 10/11 with XAMPP & Python 3.10+)  

---

## 1. System Prerequisites

Before launching the EnerVision application, ensure your workstation meets the following runtime requirements:

* **Operating System:** Windows 10 or Windows 11 (64-bit).
* **Web & Database Stack:** XAMPP for Windows (with Apache 2.4+, PHP 8.2+, MySQL 8.0+ or MariaDB 10.4+).
* **PHP CLI & Extensions:** `php.exe` accessible on system PATH or at `C:\xampp\php\php.exe`.
  * Required extensions: `pdo`, `pdo_mysql`, `mbstring`, `json`, `session`, `fileinfo`.
* **Python Runtime:** Python 3.10, 3.11, 3.12, or 3.13 (64-bit).
* **Disk Space:** At least 2.5 GB of free space for datasets, dependencies, and model artifacts.

---

## 2. One-Command Automated Setup (Recommended)

EnerVision includes automated orchestration scripts that verify system prerequisites, install missing Python packages, start the MySQL daemon if inactive, initialize the database schema, import the 24 months of real energy data, and launch the application.

### Option A: Double-Click Batch Launcher (Windows)
Double-click [`run.bat`](file:///d:/StudentsKSAProjects/Students%20Final%20Year%20Projects/G5-%20%D9%85%D8%B4%D8%B1%D9%88%D8%B9%20%D8%AA%D8%AE%D8%B1%D8%AC/Final%20Year%20Project/run.bat) in the project root directory.

### Option B: PowerShell Automation Script
Open PowerShell in the project directory and run:
```powershell
powershell -ExecutionPolicy Bypass -File .\setup_and_run.ps1
```

### Option C: Python Launcher
```powershell
python run.py
```

All three options will automatically:
1. Verify Python and run `pip install -r requirements.txt`.
2. Verify PHP and ensure `pdo_mysql` is enabled.
3. Check if MySQL is running on port 3306; if not, launch `mysqld.exe`.
4. Initialize the `enervision` database, run the DDL schema, and seed historical data.
5. Launch the PHP development server on `http://127.0.0.1:8000`.
6. Open your default web browser to the EnerVision login page.

---

## 3. Manual Step-by-Step Installation & Configuration

If you prefer to configure and launch each service manually, follow the step-by-step instructions below.

### Step 1: Python Environment Setup
1. Open PowerShell or Command Prompt in the project root directory.
2. Verify Python version:
   ```powershell
   python --version
   ```
3. Install required Python packages:
   ```powershell
   pip install -r requirements.txt
   ```
   *Core packages installed:* `pandas`, `numpy`, `scikit-learn`, `joblib`, `matplotlib`, `pymysql`, `requests`, `pytest`.

### Step 2: Database Server Initialization
1. Start MySQL from the XAMPP Control Panel by clicking **Start** next to MySQL.
2. Alternatively, launch the MySQL daemon directly from PowerShell:
   ```powershell
   & "C:\xampp\mysql\bin\mysqld.exe" --defaults-file="C:\xampp\mysql\bin\my.ini" --console
   ```
3. Create the database and execute the DDL schema:
   ```powershell
   Get-Content database/schema.sql | & "C:\xampp\mysql\bin\mysql.exe" -u root
   ```
4. Apply the Week 11 prediction schema update (if updating an existing database):
   ```powershell
   Get-Content database/migrations/week_11_predictions_update.sql | & "C:\xampp\mysql\bin\mysql.exe" -u root enervision
   ```

### Step 3: Seed Database with Historical Data & Users
Run the PHP database seeder to populate default user accounts and import the 24 months of authentic BDG2 energy records:
```powershell
& "C:\xampp\php\php.exe" database/seeds/seed_database.php
```

You can verify that the database is populated with:
```powershell
& "C:\xampp\mysql\bin\mysql.exe" -u root -e "SELECT COUNT(*) AS total_energy_records FROM enervision.energy_data; SELECT COUNT(*) AS user_count FROM enervision.users;"
```
*Expected Output:*
* `total_energy_records`: **24** (January 2016 through December 2017)
* `user_count`: **2** (Admin and Analyst)

### Step 4: Verify Backend Configuration (`backend/config/app.php`)
Open `backend/config/app.php` and verify the Python path and application settings:
```php
<?php
return [
    'app_name' => 'EnerVision',
    'version'  => '1.0.0',
    'env'      => 'development',
    
    // Path to the Python executable used by the prediction bridge
    'python_path' => 'python', // Or absolute path: 'C:\\Users\\Abdua\\AppData\\Local\\Programs\\Python\\Python313\\python.exe'
    
    // Prediction ML script relative to project root
    'ml_prediction_script' => 'ml/prediction/predict.py',
    
    // Supported prediction horizon limits
    'ml_max_horizon_months' => 12,
    
    // Target building identifier & primary meter
    'default_building_id' => 'Hog_office_Betsy',
    'default_meter_type'  => 'electricity',
];
```

### Step 5: Start the PHP Web Server
You can run EnerVision using PHP's built-in web server:
```powershell
& "C:\xampp\php\php.exe" -S 127.0.0.1:8000
```
Alternatively, place the project inside `C:\xampp\htdocs\enervision` to serve it via Apache.

---

## 4. Default Test Accounts

EnerVision comes pre-configured with two development accounts with Bcrypt-hashed credentials:

| Role | Username / Email | Password | Access Rights |
| :--- | :--- | :--- | :--- |
| **System Administrator** | `admin@enervision.local` | `AdminPassword123!` | Full Access: View analytics, generate ML predictions, upload CSV energy data, manage users. |
| **Energy Analyst** | `analyst@enervision.local` | `UserPassword123!` | Analyst Access: View historical energy dashboard, request ML forecasts, inspect prediction history. |

---

## 5. Verification & Smoke Testing

To ensure the full stack is operating correctly:

1. **Verify Backend Services & Database:**
   ```powershell
   & "C:\xampp\php\php.exe" tests/test_backend.php
   ```
   *Expected:* 41 assertions passed, 0 failures.

2. **Verify Python ML Inference Engine:**
   ```powershell
   python -m ml.prediction.predict --year 2018 --month 1 --periods 3
   ```
   *Expected:* JSON response with 3 months of predictions starting at ~181,374.44 kWh.

3. **Verify Full System Integration (End-to-End Suite):**
   ```powershell
   pytest tests/test_full_system_integration.py -v
   ```
   *Expected:* 20 passed in ~16 seconds.

---

## 6. Common Troubleshooting Scenarios

### Issue 1: Port 3306 (MySQL) Already in Use
* **Symptom:** MySQL fails to start or outputs `Address already in use`.
* **Fix:** Check if another MySQL instance is already running (e.g. from an earlier background task or Windows service) using `Get-Process mysqld`. If so, use that active instance or terminate the rogue process with `Stop-Process -Name mysqld -Force`.

### Issue 2: PHP `pdo_mysql` Extension Disabled
* **Symptom:** `Fatal error: Class 'PDO' not found` or `could not find driver`.
* **Fix:** Open `C:\xampp\php\php.ini`, locate `;extension=pdo_mysql`, remove the leading semicolon, and restart the PHP process.

### Issue 3: Python Executable Not in System PATH
* **Symptom:** `PythonPredictionBridge` throws: `'python' is not recognized as an internal or external command`.
* **Fix:** Update `'python_path'` in `backend/config/app.php` with the absolute path to your Python binary (e.g. `C:\Users\username\AppData\Local\Programs\Python\Python313\python.exe`).

