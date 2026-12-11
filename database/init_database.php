<?php
/**
 * EnerVision — Automated Database Setup & Verification Tool
 * File: database/init_database.php
 *
 * Checks, creates schema, and seeds authentic BDG2 energy records.
 * Can be run independently on any new machine via CLI.
 */

declare(strict_types=1);

require_once dirname(__DIR__) . '/backend/config/app.php';

$dbConfig = getDatabaseConfig();
$host     = $dbConfig['host'];
$port     = $dbConfig['port'];
$dbname   = $dbConfig['database'];
$user     = $dbConfig['username'];
$pass     = $dbConfig['password'];
$options  = $dbConfig['options'];

$schemaPath = __DIR__ . '/schema.sql';
$seedScript = __DIR__ . '/seeds/seed_database.php';

echo "======================================================\n";
echo " EnerVision — Database Initialization & Verification\n";
echo "======================================================\n";
echo "Connecting to MySQL server at {$host}:{$port} as user '{$user}'...\n";

try {
    $needsSchema = false;

    // 1. Try connecting directly to target database first (works on managed DBs like Filess.io / Aiven / TiDB)
    try {
        $targetDsn = "mysql:host={$host};port={$port};dbname={$dbname};charset=utf8mb4";
        $pdo = new PDO($targetDsn, $user, $pass, $options);
        echo "  [OK] Successfully connected to database '{$dbname}'.\n";
    } catch (PDOException $directEx) {
        // 2. Fallback: connect without dbname and create database if permitted (standard local XAMPP setup)
        $serverDsn = "mysql:host={$host};port={$port};charset=utf8mb4";
        $pdo = new PDO($serverDsn, $user, $pass, $options);
        echo "  [OK] Successfully connected to MySQL server.\n";

        $stmt = $pdo->prepare("SELECT SCHEMA_NAME FROM information_schema.SCHEMATA WHERE SCHEMA_NAME = :dbname");
        $stmt->execute(['dbname' => $dbname]);
        $dbExists = (bool)$stmt->fetchColumn();

        if (!$dbExists) {
            echo "  [*] Database '{$dbname}' does not exist. Creating database...\n";
            $pdo->exec("CREATE DATABASE IF NOT EXISTS `{$dbname}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci");
            echo "  [OK] Database '{$dbname}' created successfully.\n";
            $needsSchema = true;
        } else {
            echo "  [OK] Database '{$dbname}' already exists.\n";
        }

        $pdo->exec("USE `{$dbname}`");
    }

    // Check required tables
    $requiredTables = ['users', 'energy_data', 'predictions', 'reports'];
    $stmt = $pdo->query("SHOW TABLES");
    $existingTables = $stmt->fetchAll(PDO::FETCH_COLUMN);

    $missingTables = array_diff($requiredTables, $existingTables);
    if (!empty($missingTables)) {
        echo "  [*] Missing tables detected: " . implode(', ', $missingTables) . ". Applying schema...\n";
        $needsSchema = true;
    }

    if ($needsSchema) {
        if (!file_exists($schemaPath)) {
            throw new RuntimeException("Schema file not found at: {$schemaPath}");
        }
        $sql = file_get_contents($schemaPath);
        // Strip hardcoded CREATE DATABASE / USE statements so schema applies cleanly to any managed DB name
        $sql = preg_replace('/^\s*CREATE\s+DATABASE\b[^;]*;/im', '', $sql);
        $sql = preg_replace('/^\s*USE\s+`?enervision`?\s*;/im', '', $sql);
        // Strip single-line SQL comments and execute statements individually for strict cloud MySQL proxies
        $sql = preg_replace('/^\s*--.*$/m', '', $sql);
        $statements = array_filter(array_map('trim', explode(';', $sql)));
        foreach ($statements as $statement) {
            if ($statement !== '') {
                $pdo->exec($statement);
            }
        }
        echo "  [OK] Master schema applied successfully.\n";
    } else {
        echo "  [OK] All core tables exist (" . implode(', ', $requiredTables) . ").\n";
    }

    // 4. Verify user seeds
    $stmt = $pdo->query("SELECT COUNT(*) FROM `users`");
    $userCount = (int)$stmt->fetchColumn();
    if ($userCount < 2) {
        echo "  [*] Seeding default administrative & analyst user accounts...\n";
        $userStmt = $pdo->prepare("
            INSERT INTO users (name, email, password, role)
            VALUES (:name, :email, :password, :role)
            ON DUPLICATE KEY UPDATE name = VALUES(name), role = VALUES(role)
        ");

        $defaultUsers = [
            [
                'name'     => 'System Administrator',
                'email'    => 'admin@enervision.local',
                'password' => password_hash('AdminPassword123!', PASSWORD_BCRYPT),
                'role'     => 'admin'
            ],
            [
                'name'     => 'Energy Analyst',
                'email'    => 'analyst@enervision.local',
                'password' => password_hash('UserPassword123!', PASSWORD_BCRYPT),
                'role'     => 'user'
            ]
        ];

        foreach ($defaultUsers as $u) {
            $userStmt->execute($u);
        }
        echo "  [OK] User accounts verified and ready.\n";
    } else {
        echo "  [OK] Default user accounts already present ({$userCount} users).\n";
    }

    // 5. Verify energy dataset
    $stmt = $pdo->query("SELECT COUNT(*) FROM `energy_data`");
    $energyCount = (int)$stmt->fetchColumn();

    if ($energyCount < 24) {
        echo "  [*] Historical energy records missing or incomplete ({$energyCount}/24). Seeding authentic BDG2 data...\n";
        if (file_exists($seedScript)) {
            // Run seeder directly
            require $seedScript;
        } else {
            throw new RuntimeException("Seeder script not found at: {$seedScript}");
        }
    } else {
        echo "  [OK] Historical energy data verified ({$energyCount} monthly records present).\n";
    }

    echo "\n======================================================\n";
    echo " Database Initialization Completed Successfully!\n";
    echo "======================================================\n";
    exit(0);

} catch (Throwable $e) {
    echo "\n  [ERROR] Database initialization failed: " . $e->getMessage() . "\n";
    exit(1);
}
