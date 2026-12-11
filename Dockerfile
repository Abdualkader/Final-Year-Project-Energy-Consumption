# ==============================================================================
# EnerVision — Production Monolith Container (PHP 8.2 + Apache + Python ML)
# Compatible with Hugging Face Spaces (port 7860) and Render/Railway/Koyeb ($PORT)
# ==============================================================================

FROM php:8.2-apache

# Install Python 3 runtime, virtual environment tools, and SSL CA certificates
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 \
    python3-venv \
    python3-pip \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Enable required PHP extensions (PDO MySQL, MySQLi, OPcache)
RUN docker-php-ext-install -j"$(nproc)" pdo pdo_mysql mysqli opcache

# Enable Apache modules for routing & security headers
RUN a2enmod rewrite headers

# Configure PHP for environment variable visibility, uploads, and container logging
RUN { \
    echo 'variables_order = "EGPCS"'; \
    echo 'upload_max_filesize = 16M'; \
    echo 'post_max_size = 16M'; \
    echo 'memory_limit = 256M'; \
    echo 'max_execution_time = 60'; \
    echo 'log_errors = On'; \
    echo 'error_log = /dev/stderr'; \
    echo 'display_errors = Off'; \
    } > /usr/local/etc/php/conf.d/enervision.ini

# Create isolated Python virtual environment and install ML dependencies
ENV VIRTUAL_ENV=/opt/venv
RUN python3 -m venv "$VIRTUAL_ENV" \
    && "$VIRTUAL_ENV/bin/pip" install --no-cache-dir --upgrade pip

WORKDIR /var/www/html

COPY requirements.txt /tmp/requirements.txt
RUN "$VIRTUAL_ENV/bin/pip" install --no-cache-dir -r /tmp/requirements.txt \
    && rm -f /tmp/requirements.txt

# Copy application source (filtered via .dockerignore)
COPY . /var/www/html

# Install Apache security hardening rules
COPY docker/apache-security.conf /etc/apache2/conf-enabled/enervision-security.conf

# Install entrypoint script
COPY docker/entrypoint.sh /usr/local/bin/enervision-entrypoint.sh
RUN chmod +x /usr/local/bin/enervision-entrypoint.sh \
    && chown -R www-data:www-data /var/www/html

# Default production environment configuration
ENV APP_ENV=production \
    PYTHON_PATH=/opt/venv/bin/python \
    PORT=7860

EXPOSE 7860

ENTRYPOINT ["/usr/local/bin/enervision-entrypoint.sh"]
