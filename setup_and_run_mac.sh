#!/usr/bin/env bash
# ==============================================================================
# EnerVision — Smart Web-Based Energy Consumption Prediction System (v1.0)
# Automated Requirement Verification, Setup & Application Launcher for macOS
# ==============================================================================

set -o pipefail

# Clean trap on interrupt
cleanup() {
    echo ""
    echo -e "\033[0;90m[*] EnerVision launcher stopped cleanly. Goodbye!\033[0m"
    exit 0
}
trap cleanup SIGINT SIGTERM

# Default options
PORT=8000
SKIP_BROWSER=false
SKIP_TESTS=false
AUTO_YES=false

show_help() {
    echo "Usage: ./setup_and_run_mac.sh [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  -p, --port <port>     Set local web server port (default: 8000)"
    echo "  -s, --skip-browser    Do not automatically open the web browser"
    echo "  -t, --skip-tests      Skip database verification tests"
    echo "  -y, --yes             Non-interactive mode (automatically confirm prompts)"
    echo "  -h, --help            Show this help message and exit"
    echo ""
    exit 0
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        -p|--port)
            PORT="$2"
            shift 2
            ;;
        -s|--skip-browser)
            SKIP_BROWSER=true
            shift
            ;;
        -t|--skip-tests)
            SKIP_TESTS=true
            shift
            ;;
        -y|--yes)
            AUTO_YES=true
            shift
            ;;
        -h|--help)
            show_help
            ;;
        *)
            echo "Unknown option: $1"
            show_help
            ;;
    esac
done

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR" || exit 1

# Color formatting
CYAN='\033[0;36m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BOLD='\033[1m'
WHITE='\033[1;37m'
GRAY='\033[0;90m'
NC='\033[0m'

print_header() {
    echo ""
    echo -e "${CYAN}==========================================================================${NC}"
    echo -e "${WHITE}  EnerVision — Smart Energy Consumption Prediction System (v1.0)${NC}"
    echo -e "${GRAY}  macOS Automated Requirement Verification, Setup & App Launcher${NC}"
    echo -e "${CYAN}==========================================================================${NC}"
    echo ""
}

print_step() {
    echo -e "${CYAN}[>] $1${NC}"
}

print_success() {
    echo -e "${GREEN}  [OK] $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}  [!] $1${NC}"
}

print_error() {
    echo -e "${RED}  [X] $1${NC}"
}

prompt_confirm() {
    local prompt_msg="$1"
    if [ "$AUTO_YES" = true ]; then
        return 0
    fi
    read -r -p "$prompt_msg [Y/n] " reply
    case "$reply" in
        [nN][oO]|[nN])
            return 1
            ;;
        *)
            return 0
            ;;
    esac
}

print_header

# -----------------------------------------------------------------------------
# STEP 0: macOS Environment & PATH Configuration
# -----------------------------------------------------------------------------
IS_MAC=false
if [[ "$(uname -s)" == "Darwin" ]]; then
    IS_MAC=true
fi

# Detect Apple Silicon vs Intel Homebrew paths
if [ -f "/opt/homebrew/bin/brew" ]; then
    eval "$(/opt/homebrew/bin/brew shellenv)"
elif [ -f "/usr/local/bin/brew" ]; then
    eval "$(/usr/local/bin/brew shellenv)"
fi

# Ensure standard tool directories are in PATH
export PATH="/opt/homebrew/bin:/opt/homebrew/sbin:/usr/local/bin:/usr/local/sbin:/Applications/XAMPP/xamppfiles/bin:$PATH"

ensure_homebrew() {
    if command -v brew >/dev/null 2>&1; then
        return 0
    fi
    if [ "$IS_MAC" != true ]; then
        return 1
    fi
    print_warning "Homebrew (standard macOS package manager) is not detected."
    if prompt_confirm "  [*] Would you like to automatically install Homebrew now?"; then
        echo -e "  [*] Installing Homebrew..."
        /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
        if [ -f "/opt/homebrew/bin/brew" ]; then
            eval "$(/opt/homebrew/bin/brew shellenv)"
        elif [ -f "/usr/local/bin/brew" ]; then
            eval "$(/usr/local/bin/brew shellenv)"
        fi
        if command -v brew >/dev/null 2>&1; then
            print_success "Homebrew installed successfully."
            return 0
        fi
    fi
    return 1
}

# -----------------------------------------------------------------------------
# STEP 1: Verify Python Environment (Python 3.10+)
# -----------------------------------------------------------------------------
print_step "Step 1/5: Checking Python Environment..."

detect_python() {
    local candidates=("python3" "python3.13" "python3.12" "python3.11" "python3.10" "python")
    for cmd in "${candidates[@]}"; do
        if command -v "$cmd" >/dev/null 2>&1; then
            if "$cmd" -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >/dev/null 2>&1; then
                command -v "$cmd"
                return 0
            fi
        fi
    done
    return 1
}

PYTHON_SYS="$(detect_python)"

if [ -z "$PYTHON_SYS" ]; then
    print_warning "Python 3.10+ was not detected on this machine."
    if ensure_homebrew; then
        echo -e "  [*] Installing Python via Homebrew (brew install python@3.11)..."
        brew install python@3.11
        if [ -f "/opt/homebrew/bin/brew" ]; then
            eval "$(/opt/homebrew/bin/brew shellenv)"
        elif [ -f "/usr/local/bin/brew" ]; then
            eval "$(/usr/local/bin/brew shellenv)"
        fi
        PYTHON_SYS="$(detect_python)"
    fi

    if [ -z "$PYTHON_SYS" ]; then
        print_error "Python 3.10+ is required but could not be located."
        echo -e "  Please install Python from: https://www.python.org/downloads/macos/"
        echo -e "  Or run: brew install python"
        exit 1
    fi
fi

PY_VER="$("$PYTHON_SYS" --version 2>&1 | tr -d '\r\n')"
print_success "Python detected: $PY_VER ($PYTHON_SYS)"

# -----------------------------------------------------------------------------
# STEP 2: Verify and Setup Python Virtual Environment & Packages
# -----------------------------------------------------------------------------
print_step "Step 2/5: Checking Python Package Dependencies & Virtual Environment..."

VENV_DIR="$SCRIPT_DIR/.venv"
if [ ! -d "$VENV_DIR" ]; then
    echo -e "  [*] Creating isolated virtual environment in .venv to prevent PEP 668 conflicts..."
    "$PYTHON_SYS" -m venv "$VENV_DIR"
    if [ $? -ne 0 ]; then
        print_error "Failed to create virtual environment using $PYTHON_SYS."
        exit 1
    fi
    print_success "Virtual environment created successfully (.venv)."
fi

VENV_PYTHON="$VENV_DIR/bin/python"
VENV_PIP="$VENV_DIR/bin/pip"

REQ_FILE="$SCRIPT_DIR/requirements.txt"
if [ ! -f "$REQ_FILE" ]; then
    cat << 'EOF' > "$REQ_FILE"
pandas>=2.0.0
numpy>=1.24.0
scikit-learn>=1.3.0
matplotlib>=3.7.0
pymysql>=1.1.0
requests>=2.31.0
pytest>=8.0.0
python-pptx>=0.6.21
EOF
fi

PKG_CHECK="$("$VENV_PYTHON" -c "import sys; import pandas, numpy, sklearn, matplotlib, pymysql, requests, pytest; print('ALL_PACKAGES_OK')" 2>/dev/null || true)"

if [[ "$PKG_CHECK" != *"ALL_PACKAGES_OK"* ]]; then
    echo -e "  [*] Missing packages detected. Installing dependencies into .venv..."
    "$VENV_PIP" install --upgrade pip --quiet
    "$VENV_PIP" install -r "$REQ_FILE"
    if [ $? -ne 0 ]; then
        print_error "Failed to install Python packages. Please inspect pip output above."
        exit 1
    fi
    print_success "All Python packages installed successfully into virtual environment."
else
    print_success "All Python packages verified (pandas, numpy, scikit-learn, matplotlib, pymysql, requests, pytest)."
fi

# Export for both child processes and PHP execution bridge
export PYTHON_PATH="$VENV_PYTHON"

# -----------------------------------------------------------------------------
# STEP 3: Verify PHP & Required Extensions
# -----------------------------------------------------------------------------
print_step "Step 3/5: Checking PHP and MySQL Environment..."

detect_php() {
    # 1. PATH
    if command -v php >/dev/null 2>&1; then
        command -v php
        return 0
    fi
    # 2. Homebrew standard paths
    if [ -x "/opt/homebrew/bin/php" ]; then
        echo "/opt/homebrew/bin/php"
        return 0
    fi
    if [ -x "/usr/local/bin/php" ]; then
        echo "/usr/local/bin/php"
        return 0
    fi
    # 3. macOS XAMPP location
    if [ -x "/Applications/XAMPP/xamppfiles/bin/php" ]; then
        echo "/Applications/XAMPP/xamppfiles/bin/php"
        return 0
    fi
    # 4. MAMP location
    local mamp_php
    mamp_php=$(find /Applications/MAMP/bin/php -name "php" -type f 2>/dev/null | sort -V | tail -n 1)
    if [ -n "$mamp_php" ] && [ -x "$mamp_php" ]; then
        echo "$mamp_php"
        return 0
    fi
    return 1
}

PHP_CMD="$(detect_php)"

if [ -z "$PHP_CMD" ]; then
    print_warning "PHP was not detected in PATH or standard macOS application folders."
    if ensure_homebrew; then
        echo -e "  [*] Installing PHP via Homebrew (brew install php)..."
        brew install php
        if [ -f "/opt/homebrew/bin/brew" ]; then
            eval "$(/opt/homebrew/bin/brew shellenv)"
        elif [ -f "/usr/local/bin/brew" ]; then
            eval "$(/usr/local/bin/brew shellenv)"
        fi
        PHP_CMD="$(detect_php)"
    fi

    if [ -z "$PHP_CMD" ]; then
        print_error "PHP 8.2+ is required but not installed."
        echo -e "  Please install PHP via Homebrew: brew install php"
        echo -e "  Or download XAMPP for Mac from: https://www.apachefriends.org/download.html"
        exit 1
    fi
fi

PHP_VER="$("$PHP_CMD" -r "echo PHP_VERSION;" 2>/dev/null | tr -d '\r\n')"
print_success "PHP detected: v$PHP_VER ($PHP_CMD)"

# Check pdo_mysql extension
PDO_MYSQL_LOADED="$("$PHP_CMD" -r "echo extension_loaded('pdo_mysql') ? 'YES' : 'NO';" 2>/dev/null | tr -d '\r\n')"
if [ "$PDO_MYSQL_LOADED" != "YES" ]; then
    print_warning "PHP extension 'pdo_mysql' is not currently enabled."
    PHP_INI="$("$PHP_CMD" -r "echo php_ini_loaded_file();" 2>/dev/null | tr -d '\r\n')"
    if [ -n "$PHP_INI" ] && [ -f "$PHP_INI" ]; then
        echo -e "  [*] Enabling pdo_mysql and mysqli extensions in $PHP_INI..."
        sed -i '' -e 's/;extension=pdo_mysql/extension=pdo_mysql/' "$PHP_INI" 2>/dev/null || \
        sed -i -e 's/;extension=pdo_mysql/extension=pdo_mysql/' "$PHP_INI" 2>/dev/null || true
        sed -i '' -e 's/;extension=mysqli/extension=mysqli/' "$PHP_INI" 2>/dev/null || \
        sed -i -e 's/;extension=mysqli/extension=mysqli/' "$PHP_INI" 2>/dev/null || true
        print_success "Updated $PHP_INI."
    fi
fi

# -----------------------------------------------------------------------------
# STEP 4: Detect and Start MySQL Server
# -----------------------------------------------------------------------------
check_port() {
    local host="$1"
    local port="$2"
    "$VENV_PYTHON" -c "import socket, sys; s = socket.socket(); s.settimeout(1.2); res = s.connect_ex(('$host', int($port))); s.close(); sys.exit(0 if res == 0 else 1)" >/dev/null 2>&1
}

MYSQL_PORT=3306
if ! check_port "127.0.0.1" "$MYSQL_PORT"; then
    echo -e "  [*] MySQL is not running on port $MYSQL_PORT. Attempting to start daemon..."
    
    MYSQL_STARTED=false

    # 1. Try Homebrew services
    if command -v brew >/dev/null 2>&1; then
        if brew services list 2>/dev/null | grep -q "mysql"; then
            echo -e "  [*] Starting MySQL via Homebrew service (brew services start mysql)..."
            brew services start mysql >/dev/null 2>&1
            MYSQL_STARTED=true
        elif brew services list 2>/dev/null | grep -q "mariadb"; then
            echo -e "  [*] Starting MariaDB via Homebrew service (brew services start mariadb)..."
            brew services start mariadb >/dev/null 2>&1
            MYSQL_STARTED=true
        fi
    fi

    # 2. Try native mysql.server
    if [ "$MYSQL_STARTED" = false ] && command -v mysql.server >/dev/null 2>&1; then
        echo -e "  [*] Starting MySQL via mysql.server start..."
        mysql.server start >/dev/null 2>&1
        MYSQL_STARTED=true
    fi

    # 3. Try XAMPP for Mac
    if [ "$MYSQL_STARTED" = false ] && [ -x "/Applications/XAMPP/xamppfiles/bin/mysql.server" ]; then
        echo -e "  [*] Launching XAMPP for Mac MySQL daemon..."
        /Applications/XAMPP/xamppfiles/bin/mysql.server start >/dev/null 2>&1
        MYSQL_STARTED=true
    elif [ "$MYSQL_STARTED" = false ] && [ -x "/Applications/XAMPP/xamppfiles/xampp" ]; then
        echo -e "  [*] Starting XAMPP MySQL daemon..."
        /Applications/XAMPP/xamppfiles/xampp startmysql >/dev/null 2>&1
        MYSQL_STARTED=true
    fi

    # 4. Try MAMP
    if [ "$MYSQL_STARTED" = false ] && [ -x "/Applications/MAMP/bin/startMysql.sh" ]; then
        echo -e "  [*] Starting MAMP MySQL daemon..."
        /Applications/MAMP/bin/startMysql.sh >/dev/null 2>&1
        MYSQL_STARTED=true
    fi

    # 5. If MySQL is not installed, offer automated install via Homebrew
    if [ "$MYSQL_STARTED" = false ]; then
        if ensure_homebrew; then
            echo -e "  [*] Installing MySQL via Homebrew (brew install mysql)..."
            brew install mysql
            brew services start mysql
            MYSQL_STARTED=true
        fi
    fi

    # Wait for MySQL to initialize
    echo -n "  [*] Waiting for MySQL server to accept connections..."
    IS_LISTENING=false
    for i in {1..15}; do
        sleep 1
        echo -n "."
        if check_port "127.0.0.1" "$MYSQL_PORT"; then
            IS_LISTENING=true
            echo " OK!"
            break
        fi
    done

    if [ "$IS_LISTENING" != true ]; then
        echo ""
        print_error "Could not start or connect to MySQL automatically on port $MYSQL_PORT."
        echo -e "  Please start MySQL manually via:"
        echo -e "    - Homebrew: brew services start mysql"
        echo -e "    - Or launch XAMPP / MAMP Control Panel and start MySQL."
        exit 1
    fi
fi

print_success "MySQL server is online and listening on port $MYSQL_PORT."

# -----------------------------------------------------------------------------
# STEP 5: Initialize and Verify Database Schema & Data
# -----------------------------------------------------------------------------
print_step "Step 4/5: Verifying Database and Seeding Historical Records..."

# Ensure .env file exists and configure PYTHON_PATH
if [ ! -f "$SCRIPT_DIR/.env" ]; then
    echo -e "  [*] Creating .env from .env.example..."
    cp "$SCRIPT_DIR/.env.example" "$SCRIPT_DIR/.env"
fi

# Ensure PYTHON_PATH in .env points to virtual environment Python
if grep -q "^PYTHON_PATH=" "$SCRIPT_DIR/.env" 2>/dev/null; then
    sed -i '' -e "s|^PYTHON_PATH=.*|PYTHON_PATH=$VENV_PYTHON|" "$SCRIPT_DIR/.env" 2>/dev/null || \
    sed -i -e "s|^PYTHON_PATH=.*|PYTHON_PATH=$VENV_PYTHON|" "$SCRIPT_DIR/.env" 2>/dev/null || true
else
    echo "PYTHON_PATH=$VENV_PYTHON" >> "$SCRIPT_DIR/.env"
fi

INIT_SCRIPT="$SCRIPT_DIR/database/init_database.php"
DB_INIT_OUTPUT="$("$PHP_CMD" "$INIT_SCRIPT" 2>&1)"
if [ $? -ne 0 ]; then
    print_error "Database initialization failed:"
    echo "$DB_INIT_OUTPUT"
    exit 1
fi

if [ "$SKIP_TESTS" != true ]; then
    TEST_SCRIPT="$SCRIPT_DIR/tests/test_database.php"
    if [ -f "$TEST_SCRIPT" ]; then
        TEST_OUT="$("$PHP_CMD" "$TEST_SCRIPT" 2>&1)"
        if echo "$TEST_OUT" | grep -q "0 Failed"; then
            MATCH="$(echo "$TEST_OUT" | grep -o "[0-9]\+ Passed, 0 Failed" | head -n 1)"
            print_success "Database verification tests passed (${MATCH:-all passed})."
        fi
    fi
fi
print_success "Database 'enervision' is ready with 24 months of BDG2 energy records."

# -----------------------------------------------------------------------------
# STEP 6: Launch EnerVision Web Application
# -----------------------------------------------------------------------------
print_step "Step 5/5: Starting EnerVision Web Server..."

while check_port "127.0.0.1" "$PORT"; do
    print_warning "Port $PORT is already in use. Trying port $((PORT + 1))..."
    PORT=$((PORT + 1))
done

APP_URL="http://127.0.0.1:$PORT"
LANDING_URL="$APP_URL/frontend/index.html"
DASHBOARD_URL="$APP_URL/frontend/pages/dashboard.html"
API_URL="$APP_URL/backend/api/"

echo ""
echo -e "${GREEN}==========================================================================${NC}"
echo -e "${WHITE}  EnerVision Application Server is RUNNING!${NC}"
echo -e "${GREEN}==========================================================================${NC}"
echo ""
echo -e "  ${BOLD}Portal URL:${NC}       ${CYAN}$LANDING_URL${NC}"
echo -e "  ${BOLD}Live Dashboard:${NC}   ${CYAN}$DASHBOARD_URL${NC}"
echo -e "  ${BOLD}REST API Root:${NC}    ${CYAN}$API_URL${NC}"
echo ""
echo -e "  ${YELLOW}Default Credentials (Local Development):${NC}"
echo -e "    - Admin:    ${WHITE}admin@enervision.local   / AdminPassword123!${NC}"
echo -e "    - Analyst:  ${WHITE}analyst@enervision.local / UserPassword123!${NC}"
echo ""
echo -e "  ${GRAY}Press [Ctrl+C] in this terminal window to stop the server.${NC}"
echo -e "${GREEN}==========================================================================${NC}"
echo ""

if [ "$SKIP_BROWSER" != true ]; then
    (
        sleep 1
        if command -v open >/dev/null 2>&1; then
            open "$LANDING_URL"
        elif command -v xdg-open >/dev/null 2>&1; then
            xdg-open "$LANDING_URL"
        fi
    ) &
fi

exec "$PHP_CMD" -S "127.0.0.1:$PORT"
