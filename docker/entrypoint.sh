#!/usr/bin/env bash
set -e

PORT="${PORT:-7860}"

# Configure Apache to listen on dynamic platform port (HF Spaces = 7860, Render = $PORT)
sed -i "s/Listen 80/Listen ${PORT}/g" /etc/apache2/ports.conf
sed -i "s/<VirtualHost \*:80>/<VirtualHost *:${PORT}>/g" /etc/apache2/sites-available/000-default.conf

if ! grep -q "^ServerName " /etc/apache2/apache2.conf; then
    echo "ServerName localhost" >> /etc/apache2/apache2.conf
fi

# Support pasting CA certificate text directly into DB_SSL_CA_PEM (e.g., for Aiven / TiDB)
if [ -n "${DB_SSL_CA_PEM:-}" ]; then
    printf "%b\n" "$DB_SSL_CA_PEM" > /tmp/db-ca.pem
    chmod 644 /tmp/db-ca.pem
    export DB_SSL_CA="/tmp/db-ca.pem"
    export DB_SSL="${DB_SSL:-true}"
fi

echo "=========================================================================="
echo "  EnerVision Cloud Container Starting (Port: ${PORT}, Env: ${APP_ENV:-production})"
echo "  Python ML Executable: ${PYTHON_PATH:-/opt/venv/bin/python}"
echo "=========================================================================="

# Automatically initialize and seed database if DB_HOST is configured
if [ "${SKIP_DB_INIT:-false}" != "true" ]; then
    if [ -n "${DB_HOST:-}" ] && [ "${DB_HOST}" != "127.0.0.1" ] && [ "${DB_HOST}" != "localhost" ]; then
        echo "[>] Running automated database initialization & seed check against ${DB_HOST}:${DB_PORT:-3306}..."
        MAX_RETRIES=5
        ATTEMPT=1
        DB_READY=false

        while [ "$ATTEMPT" -le "$MAX_RETRIES" ]; do
            if php /var/www/html/database/init_database.php; then
                DB_READY=true
                break
            fi
            echo "[!] Database initialization attempt ${ATTEMPT}/${MAX_RETRIES} failed. Retrying in 3s..."
            ATTEMPT=$((ATTEMPT + 1))
            sleep 3
        done

        if [ "$DB_READY" != "true" ]; then
            echo "[!] WARNING: Database could not be initialized at startup."
            echo "    Verify DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASS, and DB_SSL settings."
            if [ "${FAIL_ON_DB_INIT:-false}" = "true" ]; then
                exit 1
            fi
        fi
    else
        echo "[!] DB_HOST is not configured for a remote MySQL server."
        echo "    Set DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASS in your platform Secrets/Environment Variables."
    fi
fi

exec apache2-foreground
