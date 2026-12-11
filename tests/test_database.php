<?php
/**
 * EnerVision — Database Verification Test Suite (PHP PDO)
 *
 * Validates:
 * 1. Database connectivity via PDO with proper error modes.
 * 2. Table schema existence (users, energy_data, predictions, reports).
 * 3. User security: BCrypt password hashing & role enforcement.
 * 4. Data integrity: 24 monthly records matching Week 3 aggregation.
 * 5. Unique constraint enforcement on (building_id, meter_id, year, month).
 * 6. Foreign key constraint enforcement on reports.created_by -> users.id.
 */

declare(strict_types=1);

$host = '127.0.0.1';
$port = 3306;
$dbname = 'enervision';
$user = 'root';
$pass = '';

$testsPassed = 0;
$testsFailed = 0;

function assertTest(bool $condition, string $testName): void {
    global $testsPassed, $testsFailed;
    if ($condition) {
        echo "  [PASS] {$testName}\n";
        $testsPassed++;
    } else {
        echo "  [FAIL] {$testName}\n";
        $testsFailed++;
    }
}

echo "======================================================\n";
echo " EnerVision — PHP PDO Database Verification Tests\n";
echo "======================================================\n\n";

// Test 1: PDO Connection
try {
    $dsn = "mysql:host={$host};port={$port};dbname={$dbname};charset=utf8mb4";
    $pdo = new PDO($dsn, $user, $pass, [
        PDO::ATTR_ERRMODE            => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
        PDO::ATTR_EMULATE_PREPARES   => false,
    ]);
    assertTest(true, "1. Database connection established via PDO (UTF-8 MB4)");
} catch (PDOException $e) {
    assertTest(false, "1. Database connection failed: " . $e->getMessage());
    exit(1);
}

// Test 2: Tables Existence
$expectedTables = ['energy_data', 'predictions', 'reports', 'users'];
$stmt = $pdo->query("SHOW TABLES");
$actualTables = $stmt->fetchAll(PDO::FETCH_COLUMN);
sort($actualTables);
assertTest($actualTables === $expectedTables, "2. All required tables exist (" . implode(', ', $expectedTables) . ")");

// Test 3: Users Table Integrity & Password Hashing
$stmt = $pdo->query("SELECT email, password, role FROM users ORDER BY id ASC");
$users = $stmt->fetchAll();
assertTest(count($users) === 2, "3.1 User seed count equals 2");

$adminFound = false;
$userFound = false;
foreach ($users as $u) {
    if ($u['email'] === 'admin@enervision.local' && $u['role'] === 'admin') {
        $adminFound = password_verify('AdminPassword123!', $u['password']);
    }
    if ($u['email'] === 'analyst@enervision.local' && $u['role'] === 'user') {
        $userFound = password_verify('UserPassword123!', $u['password']);
    }
}
assertTest($adminFound && $userFound, "3.2 Passwords securely hashed with BCrypt and verified via password_verify()");

// Test 4: Energy Data Record Count & Time Range
$stmt = $pdo->query("
    SELECT 
        COUNT(*) as cnt,
        MIN(record_date) as min_date,
        MAX(record_date) as max_date,
        ROUND(SUM(consumption_kwh), 2) as total_consumption,
        ROUND(AVG(consumption_kwh), 2) as avg_consumption,
        MIN(consumption_kwh) as min_consumption,
        MAX(consumption_kwh) as max_consumption
    FROM energy_data
");
$stats = $stmt->fetch();
assertTest((int)$stats['cnt'] === 24, "4.1 Energy data contains exactly 24 monthly records");
assertTest($stats['min_date'] === '2016-01-01' && $stats['max_date'] === '2017-12-01', "4.2 Record dates span exactly 2016-01-01 to 2017-12-01");
assertTest((float)$stats['total_consumption'] === 11475365.26, "4.3 Total consumption equals 11,475,365.26 kWh (BDG2 authentic sum)");

// Test 5: Energy Data Building and Meter ID Consistency
$stmt = $pdo->query("SELECT DISTINCT building_id, meter_id FROM energy_data");
$buildings = $stmt->fetchAll();
assertTest(count($buildings) === 1 && $buildings[0]['building_id'] === 'Hog_office_Betsy' && $buildings[0]['meter_id'] === 'electricity',
    "5. Target building strictly matches 'Hog_office_Betsy' and meter 'electricity'");

// Test 6: Unique Constraint on Energy Data
$duplicateCaught = false;
try {
    $stmt = $pdo->prepare("
        INSERT INTO energy_data (building_id, meter_id, record_date, month, year, consumption_kwh)
        VALUES ('Hog_office_Betsy', 'electricity', '2016-01-01', 1, 2016, 500000.00)
    ");
    $stmt->execute();
} catch (PDOException $e) {
    if ($e->getCode() === '23000') { // Integrity constraint violation (duplicate key)
        $duplicateCaught = true;
    }
}
assertTest($duplicateCaught, "6. Duplicate entry rejected by UNIQUE (building_id, meter_id, year, month) constraint");

// Test 7: Foreign Key Constraint on Reports Table
$fkViolationCaught = false;
try {
    $stmt = $pdo->prepare("
        INSERT INTO reports (building_id, report_title, report_type, start_date, end_date, summary_text, created_by)
        VALUES ('Hog_office_Betsy', 'Invalid Report', 'baseline', '2016-01-01', '2017-12-01', 'Test', 99999)
    ");
    $stmt->execute();
} catch (PDOException $e) {
    if ($e->getCode() === '23000') { // Foreign key constraint fails
        $fkViolationCaught = true;
    }
}
assertTest($fkViolationCaught, "7. Foreign key constraint correctly prevents orphan created_by in reports table");

// Test 8: Predictions Table Schema & Basic Interaction
$pdo->prepare("DELETE FROM predictions WHERE building_id = 'Hog_office_Betsy' AND meter_id = 'electricity' AND prediction_year = 2099 AND prediction_month = 1")->execute();
$stmt = $pdo->prepare("
    INSERT INTO predictions (building_id, meter_id, prediction_date, prediction_month, prediction_year, predicted_consumption_kwh, model_name, notes)
    VALUES ('Hog_office_Betsy', 'electricity', '2099-01-01', 1, 2099, 485000.00, 'Baseline-Test', 'Verification test prediction')
");
$stmt->execute();
$predId = (int)$pdo->lastInsertId();

$stmt = $pdo->prepare("SELECT predicted_consumption_kwh, model_name FROM predictions WHERE id = ?");
$stmt->execute([$predId]);
$predRow = $stmt->fetch();
assertTest($predRow && (float)$predRow['predicted_consumption_kwh'] === 485000.00, "8. Predictions table accepts model output schema and supports prepared SELECT");

// Clean up test prediction
$pdo->prepare("DELETE FROM predictions WHERE id = ?")->execute([$predId]);

// Summary
echo "\n======================================================\n";
echo " Test Results: {$testsPassed} Passed, {$testsFailed} Failed\n";
echo "======================================================\n";

if ($testsFailed > 0) {
    exit(1);
}
exit(0);
