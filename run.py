#!/usr/bin/env python3
"""
EnerVision — Automated Cross-Platform Setup & Application Runner
Checks requirements, downloads missing dependencies, ensures database is initialized,
and launches the EnerVision web application.
"""

import os
import sys
import subprocess
import socket
import webbrowser
import time
import shutil

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

def print_header():
    print("\n" + "=" * 74)
    print("  EnerVision — Smart Energy Consumption Prediction System (v1.0)")
    print("  Automated Setup, Requirement Verification & Application Launcher")
    print("=" * 74 + "\n")

def check_port(host="127.0.0.1", port=3306, timeout=1.5):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    try:
        sock.connect((host, port))
        sock.close()
        return True
    except (socket.timeout, ConnectionRefusedError, OSError):
        return False

def find_php():
    # 1. System PATH
    cmd = shutil.which("php")
    if cmd:
        return cmd
    
    # 2. macOS Homebrew & XAMPP/MAMP paths
    mac_paths = [
        "/opt/homebrew/bin/php",
        "/usr/local/bin/php",
        "/Applications/XAMPP/xamppfiles/bin/php"
    ]
    for p in mac_paths:
        if os.path.isfile(p) and os.access(p, os.X_OK):
            return p
    
    # Check MAMP
    if os.path.isdir("/Applications/MAMP/bin/php"):
        for root, dirs, files in os.walk("/Applications/MAMP/bin/php"):
            if "php" in files:
                candidate = os.path.join(root, "php")
                if os.access(candidate, os.X_OK):
                    return candidate

    # 3. Common Windows XAMPP paths
    xampp_paths = [
        r"C:\xampp\php\php.exe",
        r"D:\xampp\php\php.exe",
        r"E:\xampp\php\php.exe",
        r"C:\tools\php\php.exe"
    ]
    for p in xampp_paths:
        if os.path.isfile(p):
            return p
    return None

def find_mysqld():
    cmd = shutil.which("mysqld")
    if cmd:
        return cmd
    mac_paths = [
        "/opt/homebrew/bin/mysqld",
        "/usr/local/bin/mysqld",
        "/Applications/XAMPP/xamppfiles/bin/mysqld"
    ]
    for p in mac_paths:
        if os.path.isfile(p) and os.access(p, os.X_OK):
            return p
    xampp_paths = [
        r"C:\xampp\mysql\bin\mysqld.exe",
        r"D:\xampp\mysql\bin\mysqld.exe",
        r"E:\xampp\mysql\bin\mysqld.exe"
    ]
    for p in xampp_paths:
        if os.path.isfile(p):
            return p
    return None

def verify_python_packages():
    print("[>] Step 1/4: Checking Python package dependencies...")
    req_file = os.path.join(ROOT_DIR, "requirements.txt")
    try:
        import pandas
        import numpy
        import sklearn
        import matplotlib
        import pymysql
        import requests
        import pytest
        print("  [OK] All Python packages are installed and ready.")
    except ImportError as e:
        print(f"  [!] Missing package detected: {e.name}. Installing from requirements.txt...")
        res = subprocess.run([sys.executable, "-m", "pip", "install", "-r", req_file])
        if res.returncode != 0:
            print("  [X] Failed to install Python packages. Please inspect pip output.")
            sys.exit(1)
        print("  [OK] Python dependencies installed successfully.")

def verify_php_and_mysql():
    print("\n[>] Step 2/4: Checking PHP & MySQL environment...")
    php_path = find_php()
    if not php_path:
        print("  [X] PHP was not found in PATH or standard XAMPP paths (C:\\xampp\\php\\php.exe).")
        print("  Please install XAMPP from https://www.apachefriends.org/download.html")
        sys.exit(1)
    
    # Check PHP version
    res = subprocess.run([php_path, "-r", "echo PHP_VERSION;"], capture_output=True, text=True)
    php_ver = res.stdout.strip()
    print(f"  [OK] PHP detected: v{php_ver} ({php_path})")

    # Check MySQL port 3306
    if not check_port("127.0.0.1", 3306):
        print("  [*] MySQL is not running on port 3306. Attempting to start daemon...")
        started = False
        
        # macOS service start attempts
        if sys.platform == "darwin":
            if shutil.which("brew"):
                res = subprocess.run(["brew", "services", "start", "mysql"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                if res.returncode == 0:
                    started = True
            if not started and shutil.which("mysql.server"):
                res = subprocess.run(["mysql.server", "start"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                if res.returncode == 0:
                    started = True
            if not started and os.path.isfile("/Applications/XAMPP/xamppfiles/bin/mysql.server"):
                res = subprocess.run(["/Applications/XAMPP/xamppfiles/bin/mysql.server", "start"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                if res.returncode == 0:
                    started = True

        if not started:
            mysqld_path = find_mysqld()
            if mysqld_path and os.path.exists(mysqld_path):
                my_ini = os.path.join(os.path.dirname(mysqld_path), "my.ini")
                args = [mysqld_path, f"--defaults-file={my_ini}", "--console"] if os.path.isfile(my_ini) else [mysqld_path]
                subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                started = True

        print("  [*] Waiting for MySQL to initialize", end="", flush=True)
        for _ in range(15):
            time.sleep(1)
            print(".", end="", flush=True)
            if check_port("127.0.0.1", 3306):
                print(" OK!")
                break
        else:
            print("\n  [X] Could not start MySQL automatically on port 3306.")
            print("  Please ensure MySQL is running (e.g. 'brew services start mysql' or XAMPP) and retry.")
            sys.exit(1)
    else:
        print("  [OK] MySQL server is online and listening on port 3306.")
    
    return php_path

def init_database(php_path):
    print("\n[>] Step 3/4: Initializing and verifying database...")
    env_file = os.path.join(ROOT_DIR, ".env")
    env_example = os.path.join(ROOT_DIR, ".env.example")
    if not os.path.isfile(env_file) and os.path.isfile(env_example):
        shutil.copyfile(env_example, env_file)

    init_script = os.path.join(ROOT_DIR, "database", "init_database.php")
    res = subprocess.run([php_path, init_script])
    if res.returncode != 0:
        print("  [X] Database initialization failed. Check output above.")
        sys.exit(1)
    print("  [OK] Database 'enervision' is ready with 24 months of BDG2 energy data.")

def run_application(php_path, port=8000):
    print("\n[>] Step 4/4: Launching EnerVision web application...")
    
    # Find free port
    while check_port("127.0.0.1", port, timeout=0.3):
        port += 1
    
    app_url = f"http://127.0.0.1:{port}"
    landing_url = f"{app_url}/frontend/index.html"
    dashboard_url = f"{app_url}/frontend/pages/dashboard.html"

    print("\n" + "=" * 74)
    print("  EnerVision Application Server is RUNNING!")
    print("=" * 74)
    print(f"  Portal URL:       {landing_url}")
    print(f"  Live Dashboard:   {dashboard_url}")
    print(f"  REST API Root:    {app_url}/backend/api/")
    print("\n  Default Credentials (Local Development):")
    print("    - Admin:    admin@enervision.local   / AdminPassword123!")
    print("    - Analyst:  analyst@enervision.local / UserPassword123!")
    print("\n  Press [Ctrl+C] to stop the server.")
    print("=" * 74 + "\n")

    # Open web browser after a brief pause
    def open_browser():
        time.sleep(1)
        webbrowser.open(landing_url)
    
    import threading
    threading.Thread(target=open_browser, daemon=True).start()

    try:
        subprocess.run([php_path, "-S", f"127.0.0.1:{port}"], cwd=ROOT_DIR)
    except KeyboardInterrupt:
        print("\n\n[*] EnerVision server stopped cleanly. Goodbye!")

if __name__ == "__main__":
    print_header()
    verify_python_packages()
    php = verify_php_and_mysql()
    init_database(php)
    run_application(php)
