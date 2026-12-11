<?php
/**
 * EnerVision — Application Configuration
 *
 * Defines core application constants, environment settings, and database configurations.
 */

declare(strict_types=1);

// Application Metadata
if (!defined('APP_NAME')) {
    define('APP_NAME', 'EnerVision');
}
if (!defined('APP_VERSION')) {
    define('APP_VERSION', '1.0.0-dev');
}
if (!defined('APP_ENV')) {
    define('APP_ENV', getenv('APP_ENV') ?: 'development');
}

// Timezone
date_default_timezone_set('UTC');

// Error Reporting based on Environment
if (APP_ENV === 'development') {
    ini_set('display_errors', '1');
    ini_set('display_startup_errors', '1');
    error_reporting(E_ALL);
} else {
    ini_set('display_errors', '0');
    ini_set('display_startup_errors', '0');
    error_reporting(0);
}

// Default Target Building Configuration
if (!defined('DEFAULT_BUILDING_ID')) {
    define('DEFAULT_BUILDING_ID', 'Hog_office_Betsy');
}
if (!defined('DEFAULT_METER_ID')) {
    define('DEFAULT_METER_ID', 'electricity');
}

// Machine Learning & Python Integration Configuration
if (!defined('PYTHON_PATH')) {
    define('PYTHON_PATH', getenv('PYTHON_PATH') ?: (getenv('PYTHON_EXE') ?: 'python'));
}
if (!defined('ML_PREDICTION_SCRIPT')) {
    $script = realpath(__DIR__ . '/../../ml/prediction/predict.py');
    define('ML_PREDICTION_SCRIPT', $script ?: (__DIR__ . '/../../ml/prediction/predict.py'));
}
if (!defined('ML_MAX_HORIZON_MONTHS')) {
    define('ML_MAX_HORIZON_MONTHS', 12);
}

/**
 * Get Database Connection Configuration
 *
 * Prioritizes environment variables, with fallback to local XAMPP defaults.
 * Supports optional TLS/SSL options for managed cloud MySQL providers
 * (Aiven, TiDB Cloud, Filess.io).
 *
 * @return array<string, mixed>
 */
function getDatabaseConfig(): array
{
    $options = [
        PDO::ATTR_ERRMODE            => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
        PDO::ATTR_EMULATE_PREPARES   => false,
        PDO::MYSQL_ATTR_INIT_COMMAND => "SET NAMES utf8mb4 COLLATE utf8mb4_unicode_ci"
    ];

    $sslRaw = strtolower(trim((string)(getenv('DB_SSL') ?: '')));
    $sslEnabled = in_array($sslRaw, ['1', 'true', 'yes', 'on', 'required'], true);
    $sslCa = trim((string)(getenv('DB_SSL_CA') ?: ''));
    $sslVerifyRaw = strtolower(trim((string)(getenv('DB_SSL_VERIFY') !== false ? getenv('DB_SSL_VERIFY') : '')));

    if ($sslCa !== '' && file_exists($sslCa) && defined('PDO::MYSQL_ATTR_SSL_CA')) {
        $options[PDO::MYSQL_ATTR_SSL_CA] = $sslCa;
        if (defined('PDO::MYSQL_ATTR_SSL_VERIFY_SERVER_CERT')) {
            $options[PDO::MYSQL_ATTR_SSL_VERIFY_SERVER_CERT] = !in_array($sslVerifyRaw, ['0', 'false', 'no', 'off'], true);
        }
    } elseif ($sslEnabled && defined('PDO::MYSQL_ATTR_SSL_CA')) {
        $systemCa = '/etc/ssl/certs/ca-certificates.crt';
        if (file_exists($systemCa)) {
            $options[PDO::MYSQL_ATTR_SSL_CA] = $systemCa;
        }
        if (defined('PDO::MYSQL_ATTR_SSL_VERIFY_SERVER_CERT')) {
            // Default to false when no explicit custom CA file is supplied (supports Aiven/Filess.io)
            $verify = in_array($sslVerifyRaw, ['1', 'true', 'yes', 'on'], true);
            $options[PDO::MYSQL_ATTR_SSL_VERIFY_SERVER_CERT] = $verify;
        }
    }

    return [
        'host'     => getenv('DB_HOST') ?: '127.0.0.1',
        'port'     => (int)(getenv('DB_PORT') ?: 3306),
        'database' => getenv('DB_NAME') ?: 'enervision',
        'username' => getenv('DB_USER') ?: 'root',
        'password' => getenv('DB_PASS') !== false ? getenv('DB_PASS') : '',
        'charset'  => 'utf8mb4',
        'options'  => $options
    ];
}
