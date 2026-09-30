<?php
/**
 * EnerVision — Database Connection Manager
 *
 * Implements a robust PDO connection manager with exception handling,
 * UTF-8 MB4 character set enforcement, and prepared statement emulation disabled.
 */

declare(strict_types=1);

require_once __DIR__ . '/app.php';

class Database
{
    private static ?PDO $instance = null;

    /**
     * Private constructor to prevent direct instantiation.
     */
    private function __construct()
    {
    }

    /**
     * Get or initialize the PDO database connection singleton.
     *
     * @param array<string, mixed>|null $customConfig Optional custom configuration for testing
     * @return PDO
     * @throws RuntimeException If connection cannot be established
     */
    public static function getConnection(?array $customConfig = null): PDO
    {
        if (self::$instance === null || $customConfig !== null) {
            $config = $customConfig ?? getDatabaseConfig();

            $dsn = sprintf(
                'mysql:host=%s;port=%d;dbname=%s;charset=%s',
                $config['host'],
                $config['port'],
                $config['database'],
                $config['charset']
            );

            try {
                $pdo = new PDO(
                    $dsn,
                    $config['username'],
                    $config['password'],
                    $config['options']
                );

                if ($customConfig === null) {
                    self::$instance = $pdo;
                } else {
                    return $pdo;
                }
            } catch (PDOException $e) {
                // Log detailed error internally for debugging
                error_log(sprintf('[EnerVision DB Error] Connection failed: %s', $e->getMessage()));

                // Throw safe generic exception to avoid leaking credentials or server paths
                throw new RuntimeException(
                    'Database connection failed. Please ensure the MySQL service is running and configured correctly.',
                    (int)$e->getCode(),
                    $e
                );
            }
        }

        return self::$instance;
    }

    /**
     * Reset the static connection instance (useful for test isolation).
     */
    public static function resetConnection(): void
    {
        self::$instance = null;
    }

    /**
     * Check if database connection is currently alive.
     */
    public static function isConnected(): bool
    {
        try {
            $pdo = self::getConnection();
            $stmt = $pdo->query('SELECT 1');
            return $stmt !== false && (int)$stmt->fetchColumn() === 1;
        } catch (Throwable $e) {
            return false;
        }
    }
}
