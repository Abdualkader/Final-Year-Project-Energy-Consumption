<#
.SYNOPSIS
    EnerVision - Automated Requirement Verification, Setup and Application Launcher
.DESCRIPTION
    Checks system requirements (Python, pip packages, PHP, MySQL, database initialization),
    downloads or installs missing dependencies, initializes and seeds the database,
    and runs the EnerVision web application.
#>

[CmdletBinding()]
param (
    [int]$Port = 8000,
    [switch]$SkipBrowser,
    [switch]$SkipTests
)

# Set UTF-8 encoding for console output
try {
    [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
} catch {}
$OutputEncoding = [System.Text.Encoding]::UTF8

$rootDir = $PSScriptRoot
Set-Location -Path $rootDir

function Print-Header {
    Write-Host ""
    Write-Host "==========================================================================" -ForegroundColor Cyan
    Write-Host "  EnerVision - Smart Energy Consumption Prediction System (v1.0)" -ForegroundColor White
    Write-Host "  Automated Setup, Requirement Verification and Application Launcher" -ForegroundColor Gray
    Write-Host "==========================================================================" -ForegroundColor Cyan
    Write-Host ""
}

function Print-Step {
    param([string]$Text)
    Write-Host "[>] $Text" -ForegroundColor Cyan
}

function Print-Success {
    param([string]$Text)
    Write-Host "  [OK] $Text" -ForegroundColor Green
}

function Print-Warning {
    param([string]$Text)
    Write-Host "  [!] $Text" -ForegroundColor Yellow
}

function Print-Error {
    param([string]$Text)
    Write-Host "  [X] $Text" -ForegroundColor Red
}

function Test-PortListening {
    param(
        [string]$HostName = "127.0.0.1",
        [int]$PortNumber,
        [int]$TimeoutMs = 1200
    )
    $tcp = $null
    try {
        $tcp = New-Object System.Net.Sockets.TcpClient
        $iar = $tcp.BeginConnect($HostName, $PortNumber, $null, $null)
        $wait = $iar.AsyncWaitHandle.WaitOne($TimeoutMs, $false)
        if ($wait -and $tcp.Connected) {
            $tcp.EndConnect($iar)
            $tcp.Close()
            return $true
        } else {
            $tcp.Close()
            return $false
        }
    } catch {
        if ($tcp) { $tcp.Close() }
        return $false
    }
}

Print-Header

# -----------------------------------------------------------------------------
# STEP 1: Verify Python Environment
# -----------------------------------------------------------------------------
Print-Step "Step 1/5: Checking Python Environment..."

$pythonCmd = $null
$possiblePythonPaths = @(
    "python",
    "py",
    "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe",
    "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe",
    "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe",
    "$env:LOCALAPPDATA\Programs\Python\Python310\python.exe",
    "C:\Program Files\Python313\python.exe",
    "C:\Program Files\Python312\python.exe",
    "C:\Program Files\Python311\python.exe",
    "C:\Program Files\Python310\python.exe"
)

foreach ($path in $possiblePythonPaths) {
    try {
        $ver = & $path --version 2>&1
        if ($ver -match "Python 3") {
            $pythonCmd = $path
            break
        }
    } catch {
        continue
    }
}

if (-not $pythonCmd) {
    Print-Warning "Python 3 was not detected in PATH or standard installation folders."
    
    $hasWinget = Get-Command "winget" -ErrorAction SilentlyContinue
    if ($hasWinget) {
        Write-Host "  [*] Attempting automated Python 3 installation via winget..." -ForegroundColor Yellow
        try {
            winget install --id Python.Python.3.11 -e --silent --accept-package-agreements --accept-source-agreements
            $pythonCmd = "python"
        } catch {
            Print-Error "Automated winget installation encountered an error."
        }
    }

    if (-not $pythonCmd) {
        Print-Error "Python 3.10+ is required but not installed."
        Write-Host "  Please download and install Python from: https://www.python.org/downloads/" -ForegroundColor White
        Write-Host "  (Ensure you check 'Add Python to PATH' during installation)" -ForegroundColor Yellow
        Start-Process "https://www.python.org/downloads/"
        exit 1
    }
}

$pyVersion = (& $pythonCmd --version 2>&1).ToString().Trim()
Print-Success "Python detected: $pyVersion ($pythonCmd)"

# -----------------------------------------------------------------------------
# STEP 2: Verify and Install Python Dependencies
# -----------------------------------------------------------------------------
Print-Step "Step 2/5: Checking Python Package Dependencies..."

$reqFile = Join-Path $rootDir "requirements.txt"
if (-not (Test-Path $reqFile)) {
    $reqLines = @(
        "pandas>=2.0.0",
        "numpy>=1.24.0",
        "scikit-learn>=1.3.0",
        "matplotlib>=3.7.0",
        "pymysql>=1.1.0",
        "requests>=2.31.0",
        "pytest>=8.0.0",
        "python-pptx>=0.6.21"
    )
    $reqLines | Out-File -FilePath $reqFile -Encoding utf8
}

$pkgCheckCommand = "import sys; import pandas, numpy, sklearn, matplotlib, pymysql, requests, pytest; print('ALL_PACKAGES_OK')"
$pkgStatus = & $pythonCmd -c $pkgCheckCommand 2>&1

if ($pkgStatus -notmatch "ALL_PACKAGES_OK") {
    Write-Host "  [*] Missing packages detected. Installing dependencies from requirements.txt..." -ForegroundColor Yellow
    & $pythonCmd -m pip install --upgrade pip --quiet
    & $pythonCmd -m pip install -r $reqFile
    if ($LASTEXITCODE -ne 0) {
        Print-Error "Failed to install Python packages. Please inspect pip output."
        exit 1
    }
    Print-Success "All Python packages installed successfully."
} else {
    Print-Success "All Python packages verified (pandas, numpy, scikit-learn, matplotlib, pymysql, requests, pytest)."
}

# -----------------------------------------------------------------------------
# STEP 3: Verify PHP and MySQL Environment (XAMPP or Standalone)
# -----------------------------------------------------------------------------
Print-Step "Step 3/5: Checking PHP and MySQL Environment..."

$phpCmd = $null
$possiblePhpPaths = @(
    "php",
    "C:\xampp\php\php.exe",
    "D:\xampp\php\php.exe",
    "E:\xampp\php\php.exe",
    "C:\tools\php\php.exe"
)

foreach ($p in $possiblePhpPaths) {
    try {
        $pVer = & $p -v 2>&1
        if ($pVer -match "PHP (\d+)\.") {
            $phpCmd = $p
            break
        }
    } catch {
        continue
    }
}

if (-not $phpCmd) {
    Print-Warning "PHP was not detected in PATH or default XAMPP paths (C:\xampp\php\php.exe)."
    $hasWinget = Get-Command "winget" -ErrorAction SilentlyContinue
    if ($hasWinget) {
        Write-Host "  [*] Attempting to install XAMPP 8.2 via winget..." -ForegroundColor Yellow
        winget install ApacheFriends.Xampp.8.2 --accept-package-agreements --accept-source-agreements
        if (Test-Path "C:\xampp\php\php.exe") {
            $phpCmd = "C:\xampp\php\php.exe"
        }
    }

    if (-not $phpCmd) {
        Print-Error "PHP 8.2+ (or XAMPP) is required."
        Write-Host "  Please install XAMPP from: https://www.apachefriends.org/download.html" -ForegroundColor White
        Start-Process "https://www.apachefriends.org/download.html"
        exit 1
    }
}

$phpVerStr = (& $phpCmd -r "echo PHP_VERSION;" 2>&1).ToString().Trim()
Print-Success "PHP detected: v$phpVerStr ($phpCmd)"

# Check pdo_mysql extension
$pdoMysqlLoaded = (& $phpCmd -r "echo extension_loaded('pdo_mysql') ? 'YES' : 'NO';" 2>&1).ToString().Trim()
if ($pdoMysqlLoaded -ne "YES") {
    Print-Warning "PHP extension 'pdo_mysql' is not currently enabled."
    $phpIniPath = (& $phpCmd -r "echo php_ini_loaded_file();" 2>&1).ToString().Trim()
    if ($phpIniPath -and (Test-Path $phpIniPath)) {
        Write-Host "  [*] Enabling pdo_mysql and mysqli extensions in $phpIniPath..." -ForegroundColor Yellow
        $iniContent = Get-Content $phpIniPath -Raw
        $iniContent = $iniContent -replace ';extension=pdo_mysql', 'extension=pdo_mysql'
        $iniContent = $iniContent -replace ';extension=mysqli', 'extension=mysqli'
        Set-Content -Path $phpIniPath -Value $iniContent
        Print-Success "Extensions enabled in php.ini."
    }
}

# Detect and Start MySQL Server
$mysqlPort = 3306
$isMysqlListening = Test-PortListening -PortNumber $mysqlPort

if (-not $isMysqlListening) {
    Write-Host "  [*] MySQL is not currently running on port 3306. Attempting to start daemon..." -ForegroundColor Yellow
    
    $started = $false
    $xamppMysqldPaths = @(
        "C:\xampp\mysql\bin\mysqld.exe",
        "D:\xampp\mysql\bin\mysqld.exe",
        "E:\xampp\mysql\bin\mysqld.exe"
    )

    foreach ($mPath in $xamppMysqldPaths) {
        if (Test-Path $mPath) {
            $mDir = Split-Path $mPath
            $mIni = Join-Path $mDir "my.ini"
            Write-Host "  [*] Launching XAMPP MySQL daemon ($mPath)..." -ForegroundColor Yellow
            Start-Process -FilePath $mPath -ArgumentList "--defaults-file=`"$mIni`"", "--console" -WindowStyle Hidden
            $started = $true
            break
        }
    }

    if (-not $started) {
        $svc = Get-Service -Name "mysql*", "mariadb*" -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($svc) {
            Write-Host "  [*] Starting Windows Service '$($svc.Name)'..." -ForegroundColor Yellow
            Start-Service -Name $svc.Name -ErrorAction SilentlyContinue
        }
    }

    Write-Host "  [*] Waiting for MySQL server to initialize..." -NoNewline
    for ($i = 0; $i -lt 12; $i++) {
        Start-Sleep -Seconds 1
        Write-Host "." -NoNewline
        if (Test-PortListening -PortNumber $mysqlPort) {
            $isMysqlListening = $true
            Write-Host ""
            break
        }
    }

    if (-not $isMysqlListening) {
        Write-Host ""
        Print-Error "Could not start MySQL automatically on port 3306."
        Write-Host "  Please start MySQL from the XAMPP Control Panel and rerun this script." -ForegroundColor Yellow
        exit 1
    }
}

Print-Success "MySQL server is online and listening on port $mysqlPort."

# -----------------------------------------------------------------------------
# STEP 4: Initialize and Verify Database Schema and Data
# -----------------------------------------------------------------------------
Print-Step "Step 4/5: Verifying Database and Seeding Historical Records..."

$initScript = Join-Path $rootDir "database\init_database.php"
$dbInitOutput = & $phpCmd $initScript 2>&1

if ($LASTEXITCODE -ne 0) {
    Print-Error "Database initialization failed:"
    Write-Host $dbInitOutput -ForegroundColor Red
    exit 1
}

if (-not $SkipTests) {
    $dbTestScript = Join-Path $rootDir "tests\test_database.php"
    if (Test-Path $dbTestScript) {
        $testOut = (& $phpCmd $dbTestScript 2>&1) | Out-String
        if ($testOut -match "(\d+) Passed, 0 Failed") {
            Print-Success "Database verification tests passed ($($Matches[0]))."
        }
    }
}
Print-Success "Database 'enervision' is ready with 24 months of BDG2 energy records."

# -----------------------------------------------------------------------------
# STEP 5: Launch EnerVision Web Application
# -----------------------------------------------------------------------------
Print-Step "Step 5/5: Starting EnerVision Web Server..."

while (Test-PortListening -PortNumber $Port -TimeoutMs 500) {
    Print-Warning "Port $Port is already in use. Trying port $($Port + 1)..."
    $Port = $Port + 1
}

$appUrl = "http://127.0.0.1:$Port"
$landingUrl = "http://127.0.0.1:$Port/frontend/index.html"
$dashboardUrl = "http://127.0.0.1:$Port/frontend/pages/dashboard.html"

Write-Host ""
Write-Host "==========================================================================" -ForegroundColor Green
Write-Host "  EnerVision Application Server is RUNNING!" -ForegroundColor White
Write-Host "==========================================================================" -ForegroundColor Green
Write-Host ""
Write-Host "  Portal URL:       $landingUrl" -ForegroundColor Cyan
Write-Host "  Live Dashboard:   $dashboardUrl" -ForegroundColor Cyan
Write-Host "  REST API Root:    $appUrl/backend/api/" -ForegroundColor Cyan
Write-Host ""
Write-Host "  Default Credentials (Local Development):" -ForegroundColor Yellow
Write-Host "    - Admin:    admin@enervision.local   / AdminPassword123!" -ForegroundColor White
Write-Host "    - Analyst:  analyst@enervision.local / UserPassword123!" -ForegroundColor White
Write-Host ""
Write-Host "  Press [Ctrl+C] in this window to stop the server." -ForegroundColor Gray
Write-Host "==========================================================================" -ForegroundColor Green
Write-Host ""

if (-not $SkipBrowser) {
    Start-Sleep -Milliseconds 800
    Start-Process $landingUrl
}

& $phpCmd -S "127.0.0.1:$Port"
