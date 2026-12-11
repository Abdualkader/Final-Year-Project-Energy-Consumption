# EnerVision — Installation, Configuration, and Setup Guide

> **Document:** `docs/installation_and_setup.md`  
> **System Name:** EnerVision (Smart Web-Based Energy Consumption Prediction System)  
> **Target Environment:** Local Workstation (XAMPP + Python venv)  
> **Supported OS:** Windows 10/11, Linux (Ubuntu/Debian), macOS  
> **Milestone:** Final Graduation Release (Week 14)  

---

## 1. System Requirements & Prerequisites

EnerVision is designed to run reliably on standard academic and developer hardware without cloud subscriptions, container clusters, or paid proprietary software licenses.

| Component | Minimum Specification | Recommended Specification |
| :--- | :--- | :--- |
| **Processor** | Dual-Core x86_64 / ARM64 | Quad-Core CPU or higher |
| **Memory (RAM)** | 4 GB | 8 GB or higher |
| **Storage** | 1 GB free disk space | SSD with 2 GB free disk space |
| **Web Server / PHP** | PHP 8.1+ CLI or Apache | **PHP 8.2+** with `pdo_mysql`, `mbstring`, `json` |
| **Database Server** | MySQL 5.7+ or MariaDB 10.4+ | **MySQL 8.0+** (InnoDB default) |
| **Python Environment**| Python 3.10 | **Python 3.11–3.13** with `pip` and `venv` |
| **Web Browser** | Modern HTML5 Browser | Google Chrome 120+, Edge 120+, or Firefox 120+ |

---

## 2. Quick-Start Automated Demonstration Setup

For academic committee evaluation and fast live demonstrations, three automated launcher scripts are provided in the repository root:

### Option A: Windows Batch Launcher (One-Click)
Double-click `run.bat` or execute in Windows Command Prompt:
```cmd
run.bat
```
* Automatically verifies MySQL daemon availability on port 3306.
* Detects or spawns the virtual Python environment.
* Launches the PHP built-in web server on `http://127.0.0.1:8000`.
* Opens the default web browser directly to the EnerVision login page.

### Option B: PowerShell Automated Setup & Verification
Run the PowerShell setup orchestrator:
```powershell
.\setup_and_run.ps1
```
* Validates PHP, MySQL, and Python installations.
* Installs missing Python dependencies into `venv`.
* Initializes and seeds the database if empty.
* Executes a diagnostic pre-flight health check before launching the server.

### Option C: Python Cross-Platform Orchestrator
Execute from terminal:
```bash
python run.py
```
* Runs on Windows, Linux, and macOS.
* Spawns non-blocking server processes and listens for graceful shutdown (`Ctrl+C`).

### Option D: macOS Quick Launcher & Setup Orchestrator (Apple Silicon & Intel)
Execute from Terminal:
```bash
chmod +x run_mac.sh setup_and_run_mac.sh
./run_mac.sh
```
*(Or directly: `./setup_and_run_mac.sh --port 8000`)*
* Full Apple Silicon (M1/M2/M3/M4) and Intel x86_64 auto-detection.
* Automatic Homebrew environment detection (`/opt/homebrew` and `/usr/local`).
* Creates isolated `.venv` to prevent PEP 668 restrictions on modern macOS Python versions.
* Automatically checks/installs dependencies from `requirements.txt`.
* Automatically starts MySQL via `brew services`, `mysql.server`, or XAMPP/MAMP for Mac.
* Initializes and seeds database, then launches PHP server and opens default macOS browser.

---

## 3. Manual Step-by-Step Installation

If configuring manually inside an existing XAMPP or custom LAMP/LEMP environment:

### Step 1: Clone or Place Repository
Place the project directory in your web server document root or any local development directory:
```bash
cd C:\xampp\htdocs
git clone <repository_url> enervision
cd enervision
```

### Step 2: Database Initialization & Seeding
1. Start MySQL via the XAMPP Control Panel or terminal service (`mysqld`).
2. Log in to the MySQL command-line client or open phpMyAdmin (`http://localhost/phpmyadmin`):
   ```cmd
   mysql -u root -p
   ```
3. Execute the SQL scripts in strict sequence:
   ```sql
   -- 1. Create database and tables
   SOURCE database/schema.sql;

   -- 2. Seed default users and 24 months of verified BDG2 historical energy records
   SOURCE database/seeds/seed_data.sql;
   ```
   *(Alternatively, run: `php database/seeds/seed_database.php`)*
4. Verify record counts:
   ```sql
   USE enervision;
   SELECT COUNT(*) FROM energy_data; -- Must return 24
   SELECT COUNT(*) FROM users;       -- Must return 2
   ```

### Step 3: Application Configuration
1. In the project root, duplicate `.env.example` as `.env`:
   ```bash
   cp .env.example .env
   ```
2. Verify or update backend credentials in `backend/config/config.php` or `.env`:
   ```php
   define('DB_HOST', '127.0.0.1');
   define('DB_PORT', 3306);
   define('DB_NAME', 'enervision');
   define('DB_USER', 'root');
   define('DB_PASS', ''); // Set your MySQL password if non-empty
   ```
3. Ensure PHP has required extensions enabled in `php.ini`:
   ```ini
   extension=pdo_mysql
   extension=mbstring
   extension=openssl
   ```

### Step 4: Python Scientific Environment Setup
1. Create a dedicated virtual environment:
   ```bash
   python -m venv venv
   ```
2. Activate the virtual environment:
   - **Windows:**
     ```cmd
     venv\Scripts\activate
     ```
   - **Linux / macOS:**
     ```bash
     source venv/bin/activate
     ```
3. Install required machine learning and data processing libraries:
   ```bash
   pip install -r requirements.txt
   ```
4. Verify model artifacts exist:
   ```bash
   python -c "import joblib; m = joblib.load('ml/models/candidate_model_v2.joblib'); print('Model loaded successfully:', type(m))"
   ```

### Step 5: Start Web Application
Start PHP's built-in development web server from the project root:
```bash
php -S 127.0.0.1:8000
```
*Open your web browser and navigate to:*  
**`http://127.0.0.1:8000`**

---

## 4. Default Demonstration Credentials

| Role | Email | Password | Access Capabilities |
| :--- | :--- | :--- | :--- |
| **System Administrator** | `admin@enervision.local` | `AdminPassword123!` | Full system access, CSV import, prediction generation, reports |
| **Energy Analyst** | `analyst@enervision.local` | `UserPassword123!` | View dashboard, filter energy data, generate predictions, export reports |

---

## 5. Verification & Health Check Checklist

To confirm complete system integrity before the academic demonstration:

```bash
# 1. Test PHP and Database Connectivity
php tests/test_prediction_integration.php

# 2. Run Comprehensive Automated QA Test Suite (276 tests)
pytest tests/ -v

# 3. Test API Endpoint via cURL or Browser
curl -s http://127.0.0.1:8000/backend/api/energy/index.php?limit=1 | head -n 10
```

Expected JSON response from `/backend/api/energy/index.php`:
```json
{
  "status": "success",
  "data": [
    {
      "building_id": "Hog_office_Betsy",
      "meter_id": "electricity",
      "year": 2016,
      "month": 1,
      "consumption_kwh": "181858.940"
    }
  ],
  "total_records": 24
}
```

---

## 6. Troubleshooting Common Issues

### Issue 1: "Database connection failed (Connection refused)"
* **Cause:** MySQL service is not running or listening on a different port.
* **Resolution:** Open XAMPP Control Panel and click "Start" next to MySQL. If using a custom port (e.g. 3307), update `DB_PORT` in `backend/config/config.php`.

### Issue 2: "Python executable not found" during Prediction
* **Cause:** PHP cannot find `python` in system `PATH`.
* **Resolution:** Specify the absolute path to your Python virtual environment executable in `backend/config/config.php`:
  ```php
  define('PYTHON_PATH', 'C:/path/to/enervision/venv/Scripts/python.exe');
  ```

### Issue 3: "Call to undefined function pdo_mysql"
* **Cause:** The `php_pdo_mysql` extension is commented out in `php.ini`.
* **Resolution:** Open `php.ini` in `C:\xampp\php\php.ini`, uncomment `extension=pdo_mysql`, and restart Apache/PHP.
