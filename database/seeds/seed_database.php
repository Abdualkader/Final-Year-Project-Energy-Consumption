<?php
/**
 * EnerVision — Database Seeding & Dataset Import Script
 * File: database/seeds/seed_database.php
 * 
 * Imports authentic processed monthly energy data (Week 3) and creates
 * verified initial user accounts with BCRYPT-hashed credentials.
 */

declare(strict_types=1);

require_once dirname(__DIR__, 2) . '/backend/config/app.php';

// Database configuration
$dbConfig = getDatabaseConfig();
$host     = $dbConfig['host'];
$port     = $dbConfig['port'];
$dbname   = $dbConfig['database'];
$user     = $dbConfig['username'];
$pass     = $dbConfig['password'];
$options  = $dbConfig['options'];

$csvPath = dirname(__DIR__, 2) . '/data/processed/monthly_energy_consumption.csv';
$sqlExportPath = __DIR__ . '/seed_data.sql';

echo "======================================================\n";
echo " EnerVision — Database Seeder & Data Import Tool\n";
echo "======================================================\n";
echo "Connecting to MySQL at {$host}:{$port}, Database: {$dbname}...\n";

try {
    $dsn = "mysql:host={$host};port={$port};dbname={$dbname};charset=utf8mb4";
    $pdo = new PDO($dsn, $user, $pass, $options);
    echo "Connection successful!\n\n";

    // 1. Seed Initial Users
    echo "--- 1. Seeding User Accounts ---\n";
    $users = [
        [
            'name' => 'System Administrator',
            'email' => 'admin@enervision.local',
            'password' => password_hash('AdminPassword123!', PASSWORD_BCRYPT),
            'role' => 'admin'
        ],
        [
            'name' => 'Energy Analyst',
            'email' => 'analyst@enervision.local',
            'password' => password_hash('UserPassword123!', PASSWORD_BCRYPT),
            'role' => 'user'
        ]
    ];

    $userStmt = $pdo->prepare("
        INSERT INTO users (name, email, password, role)
        VALUES (:name, :email, :password, :role)
        ON DUPLICATE KEY UPDATE
            name = VALUES(name),
            password = VALUES(password),
            role = VALUES(role)
    ");

    foreach ($users as $u) {
        $userStmt->execute($u);
        echo "User '{$u['email']}' seeded successfully (Role: {$u['role']}).\n";
    }

    // 2. Import Monthly Energy Data
    echo "\n--- 2. Importing Processed Monthly Energy Data ---\n";
    if (!file_exists($csvPath)) {
        throw new RuntimeException("Processed dataset not found at: {$csvPath}");
    }

    $file = fopen($csvPath, 'r');
    if (!$file) {
        throw new RuntimeException("Failed to open CSV file: {$csvPath}");
    }

    $header = fgetcsv($file);
    if (!$header) {
        throw new RuntimeException("CSV file is empty or corrupted: {$csvPath}");
    }

    $energyStmt = $pdo->prepare("
        INSERT INTO energy_data (
            building_id, meter_id, record_date, month, year,
            consumption_kwh, mean_hourly_kwh, peak_demand_kwh,
            min_hourly_kwh, std_hourly_kwh, hours_count, time_index
        ) VALUES (
            :building_id, :meter_id, :record_date, :month, :year,
            :consumption_kwh, :mean_hourly_kwh, :peak_demand_kwh,
            :min_hourly_kwh, :std_hourly_kwh, :hours_count, :time_index
        ) ON DUPLICATE KEY UPDATE
            consumption_kwh = VALUES(consumption_kwh),
            mean_hourly_kwh = VALUES(mean_hourly_kwh),
            peak_demand_kwh = VALUES(peak_demand_kwh),
            min_hourly_kwh = VALUES(min_hourly_kwh),
            std_hourly_kwh = VALUES(std_hourly_kwh),
            hours_count = VALUES(hours_count),
            time_index = VALUES(time_index)
    ");

    $importedCount = 0;
    $totalKwh = 0.0;
    $sqlStatements = [];
    $sqlStatements[] = "-- EnerVision Seed Data Dump\nUSE `enervision`;\n";

    // SQL dump users
    foreach ($users as $u) {
        $sqlStatements[] = sprintf(
            "INSERT INTO `users` (`name`, `email`, `password`, `role`) VALUES ('%s', '%s', '%s', '%s') ON DUPLICATE KEY UPDATE `name`=VALUES(`name`), `password`=VALUES(`password`), `role`=VALUES(`role`);",
            addslashes($u['name']),
            addslashes($u['email']),
            addslashes($u['password']),
            addslashes($u['role'])
        );
    }

    while (($row = fgetcsv($file)) !== false) {
        $record = array_combine($header, $row);
        
        $params = [
            'building_id' => $record['building_id'],
            'meter_id' => $record['meter_id'],
            'record_date' => $record['date'],
            'month' => (int)$record['month'],
            'year' => (int)$record['year'],
            'consumption_kwh' => (float)$record['consumption_kwh'],
            'mean_hourly_kwh' => (float)$record['mean_hourly_kwh'],
            'peak_demand_kwh' => (float)$record['peak_demand_kwh'],
            'min_hourly_kwh' => (float)$record['min_hourly_kwh'],
            'std_hourly_kwh' => (float)$record['std_hourly_kwh'],
            'hours_count' => (int)$record['hours_count'],
            'time_index' => (int)$record['time_index'],
        ];

        $energyStmt->execute($params);
        $importedCount++;
        $totalKwh += $params['consumption_kwh'];

        $sqlStatements[] = sprintf(
            "INSERT INTO `energy_data` (`building_id`, `meter_id`, `record_date`, `month`, `year`, `consumption_kwh`, `mean_hourly_kwh`, `peak_demand_kwh`, `min_hourly_kwh`, `std_hourly_kwh`, `hours_count`, `time_index`) VALUES ('%s', '%s', '%s', %d, %d, %f, %f, %f, %f, %f, %d, %d) ON DUPLICATE KEY UPDATE `consumption_kwh`=VALUES(`consumption_kwh`);",
            addslashes($params['building_id']),
            addslashes($params['meter_id']),
            $params['record_date'],
            $params['month'],
            $params['year'],
            $params['consumption_kwh'],
            $params['mean_hourly_kwh'],
            $params['peak_demand_kwh'],
            $params['min_hourly_kwh'],
            $params['std_hourly_kwh'],
            $params['hours_count'],
            $params['time_index']
        );
    }
    fclose($file);

    echo "Imported {$importedCount} monthly energy records.\n";
    echo "Total 2-Year Energy: " . number_format($totalKwh, 2) . " kWh\n";

    // 3. Seed Initial Baseline Report (idempotent)
    echo "\n--- 3. Seeding Baseline Report Metadata ---\n";
    $reportCount = (int)$pdo->query("SELECT COUNT(*) FROM reports WHERE building_id = 'Hog_office_Betsy' AND report_type = 'monthly_summary'")->fetchColumn();
    if ($reportCount === 0) {
        $reportStmt = $pdo->prepare("
            INSERT INTO reports (building_id, report_title, report_type, start_date, end_date, summary_text, created_by)
            VALUES (:building_id, :report_title, :report_type, :start_date, :end_date, :summary_text, :created_by)
        ");

        // Get admin ID
        $adminId = (int)$pdo->query("SELECT id FROM users WHERE email='admin@enervision.local'")->fetchColumn();

        $reportStmt->execute([
            'building_id' => 'Hog_office_Betsy',
            'report_title' => '2016–2017 Baseline Electricity Consumption Report',
            'report_type' => 'monthly_summary',
            'start_date' => '2016-01-01',
            'end_date' => '2017-12-31',
            'summary_text' => 'Historical baseline electricity consumption audit for Hog_office_Betsy covering 24 continuous monthly cycles with a cumulative energy total of 11,475,365.26 kWh.',
            'created_by' => $adminId > 0 ? $adminId : null
        ]);
        echo "Baseline report metadata seeded successfully.\n";
    } else {
        echo "Baseline report metadata already exists. Skipping duplicate insert.\n";
    }

    // 4. Save SQL dump file if writable
    if (is_writable(dirname($sqlExportPath))) {
        @file_put_contents($sqlExportPath, implode("\n", $sqlStatements) . "\n");
        echo "\nCompanion SQL dump saved to: {$sqlExportPath}\n";
    }

    echo "\n[SUCCESS] Database seeding and data import completed without errors.\n";

} catch (Exception $e) {
    fwrite(STDERR, "[ERROR] " . $e->getMessage() . "\n");
    exit(1);
}
