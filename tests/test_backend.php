<?php
/**
 * EnerVision — Backend Foundation & Services Test Suite (PHP)
 *
 * Validates:
 * 1. Database Connection & Singleton lifecycle
 * 2. EnergyDataService read queries, filtering, and summary analytics
 * 3. EnergyDataService CRUD operations & duplicate constraints
 * 4. Validation Engine error reporting & boundary checks
 * 5. UserService user management, password hashing, and authentication verification
 * 6. PredictionService read/write functionality
 * 7. AuthMiddleware session management
 */

declare(strict_types=1);

require_once __DIR__ . '/../backend/config/database.php';
require_once __DIR__ . '/../backend/models/User.php';
require_once __DIR__ . '/../backend/models/EnergyData.php';
require_once __DIR__ . '/../backend/models/Prediction.php';
require_once __DIR__ . '/../backend/services/EnergyDataService.php';
require_once __DIR__ . '/../backend/services/UserService.php';
require_once __DIR__ . '/../backend/services/PredictionService.php';
require_once __DIR__ . '/../backend/utils/validation.php';
require_once __DIR__ . '/../backend/middleware/auth.php';

$testsPassed = 0;
$testsFailed = 0;

function runTest(bool $condition, string $testName, string $details = ''): void {
    global $testsPassed, $testsFailed;
    if ($condition) {
        echo "  [PASS] {$testName}\n";
        $testsPassed++;
    } else {
        echo "  [FAIL] {$testName}" . ($details ? " ({$details})" : "") . "\n";
        $testsFailed++;
    }
}

// Start session prior to output to prevent headers_sent warnings in CLI
AuthMiddleware::startSession();

echo "======================================================\n";
echo " EnerVision — Week 5 Backend Foundation Test Suite\n";
echo "======================================================\n\n";

// --- 1. Database Connection Tests ---
echo "--- 1. Database Connection Tests ---\n";
runTest(Database::isConnected(), "1.1 Database connection is alive");
$pdo = Database::getConnection();
runTest($pdo instanceof PDO, "1.2 Database::getConnection() returns PDO instance");
runTest($pdo->getAttribute(PDO::ATTR_ERRMODE) === PDO::ERRMODE_EXCEPTION, "1.3 PDO error mode is ERRMODE_EXCEPTION");
runTest(!$pdo->getAttribute(PDO::ATTR_EMULATE_PREPARES), "1.4 Prepared statement emulation is disabled (native MySQL prepares)");

// --- 2. EnergyDataService Read & Query Tests ---
echo "\n--- 2. EnergyDataService Query & Aggregation Tests ---\n";
$energyService = new EnergyDataService($pdo);

$allRecords = $energyService->getAll('Hog_office_Betsy', 'electricity');
runTest(count($allRecords) === 24, "2.1 getAll() returns 24 historical monthly records");

$records2016 = $energyService->getByYear(2016);
runTest(count($records2016) === 12, "2.2 getByYear(2016) returns 12 records");

$records2017 = $energyService->getByYear(2017);
runTest(count($records2017) === 12, "2.3 getByYear(2017) returns 12 records");

$julyRecords = $energyService->getByMonth(7);
runTest(count($julyRecords) === 2, "2.4 getByMonth(7) returns 2 seasonal summer peaks (2016 & 2017)");

$rangeRecords = $energyService->getByDateRange('2016-01-01', '2016-06-01');
runTest(count($rangeRecords) === 6, "2.5 getByDateRange() returns 6 records for H1 2016");

$yearRangeRecords = $energyService->getByYearRange(2016, 2017);
runTest(count($yearRangeRecords) === 24, "2.6 getByYearRange(2016, 2017) returns 24 records");

$summary = $energyService->getSummaryMetrics();
runTest(
    $summary['total_records'] === 24 &&
    (float)$summary['total_consumption_kwh'] === 11475365.26 &&
    (float)$summary['min_consumption_kwh'] === 202201.65 &&
    (float)$summary['max_consumption_kwh'] === 1002230.32,
    "2.7 getSummaryMetrics() returns authentic cumulative figures (11,475,365.26 kWh)"
);

$singleRecord = $energyService->getById(1);
runTest(
    $singleRecord !== null && $singleRecord->building_id === 'Hog_office_Betsy' && $singleRecord->year === 2016,
    "2.8 getById(1) returns hydrated EnergyData model object"
);

// --- 3. EnergyDataService CRUD Operations ---
echo "\n--- 3. EnergyDataService CRUD Operations ---\n";
// Create test record for 2018-01 (outside the 2016-2017 baseline)
$testCreateData = [
    'building_id'     => 'Hog_office_Betsy',
    'meter_id'        => 'electricity',
    'year'            => 2018,
    'month'           => 1,
    'consumption_kwh' => 450000.50,
    'mean_hourly_kwh' => 604.84,
    'peak_demand_kwh' => 950.00,
    'min_hourly_kwh'  => 310.00,
    'hours_count'     => 744,
    'time_index'      => 24
];

$createdRecord = $energyService->create($testCreateData);
runTest(
    $createdRecord->id !== null && $createdRecord->year === 2018 && $createdRecord->month === 1,
    "3.1 create() inserts new valid energy record with generated ID"
);

// Duplicate check
$duplicateBlocked = false;
try {
    $energyService->create($testCreateData);
} catch (InvalidArgumentException $e) {
    $duplicateBlocked = true;
}
runTest($duplicateBlocked, "3.2 create() blocks duplicate (building_id, meter_id, year, month)");

// Update test record
$updatedRecord = $energyService->update($createdRecord->id, [
    'consumption_kwh' => 465000.75,
    'peak_demand_kwh' => 980.50,
]);
runTest(
    (float)$updatedRecord->consumption_kwh === 465000.75 && (float)$updatedRecord->peak_demand_kwh === 980.50,
    "3.3 update() modifies energy record values accurately"
);

// Delete test record
$deleteResult = $energyService->delete($createdRecord->id);
$fetchDeleted = $energyService->getById($createdRecord->id);
runTest($deleteResult && $fetchDeleted === null, "3.4 delete() removes record and getById() returns null");

// Delete non-existent ID
$nonExistentCaught = false;
try {
    $energyService->delete(999999);
} catch (InvalidArgumentException $e) {
    $nonExistentCaught = true;
}
runTest($nonExistentCaught, "3.5 delete() rejects non-existent record with exception");

// --- 4. Validation Engine Tests ---
echo "\n--- 4. Validation Engine Boundary Tests ---\n";
$v1 = new Validation();
$v1->required('year', '')
   ->year('year', 1980)
   ->month('month', 13)
   ->consumption('consumption_kwh', -50.0)
   ->email('email', 'not-an-email');
runTest(!$v1->isValid() && count($v1->getFlattenedErrors()) === 5, "4.1 Validation engine catches required, year, month, consumption, email errors");

$v2 = new Validation();
$v2->required('name', 'Admin')
   ->year('year', 2017)
   ->month('month', 12)
   ->consumption('consumption_kwh', 450000.0)
   ->email('email', 'valid@enervision.local');
runTest($v2->isValid(), "4.2 Validation engine approves valid inputs");

// --- 5. UserService & Authentication Tests ---
echo "\n--- 5. UserService & Authentication Tests ---\n";
$userService = new UserService($pdo);

$admin = $userService->findByEmail('admin@enervision.local');
runTest($admin !== null && $admin->role === 'admin', "5.1 findByEmail() finds seeded admin user");

$validLogin = $userService->verifyCredentials('admin@enervision.local', 'AdminPassword123!');
runTest($validLogin !== null && $validLogin->email === 'admin@enervision.local', "5.2 verifyCredentials() succeeds with valid password");

$invalidLogin = $userService->verifyCredentials('admin@enervision.local', 'WrongPassword123!');
runTest($invalidLogin === null, "5.3 verifyCredentials() rejects incorrect password");

runTest($userService->emailExists('admin@enervision.local'), "5.4 emailExists() confirms existing email");
runTest(!$userService->emailExists('unknown@enervision.local'), "5.5 emailExists() returns false for unregistered email");

// Create temporary user
$newUserData = [
    'name'     => 'QA Test Analyst',
    'email'    => 'qa_test_' . time() . '@enervision.local',
    'password' => 'StrongTestPass2026!',
    'role'     => 'user',
];
$createdUser = $userService->create($newUserData);
runTest($createdUser->id !== null && password_verify('StrongTestPass2026!', $createdUser->password),
    "5.6 create() creates new user with BCrypt hashed password"
);

// Cleanup temporary user
$pdo->prepare("DELETE FROM users WHERE id = :id")->execute([':id' => $createdUser->id]);

// --- 6. PredictionService Tests ---
echo "\n--- 6. PredictionService Preparedness Tests ---\n";
$predService = new PredictionService($pdo);

$testPred = $predService->savePrediction([
    'building_id'               => 'Hog_office_Betsy',
    'meter_id'                  => 'electricity',
    'prediction_year'           => 2018,
    'prediction_month'          => 2,
    'predicted_consumption_kwh' => 472000.25,
    'model_name'                => 'BaselineLinearRegression',
    'model_version'             => 'v1.0.0-test',
    'notes'                     => 'Week 5 backend readiness test prediction'
]);
runTest($testPred->id !== null && (float)$testPred->predicted_consumption_kwh === 472000.25,
    "6.1 savePrediction() stores prediction record in predictions table"
);

$retrievedPred = $predService->getById($testPred->id);
runTest($retrievedPred !== null && $retrievedPred->model_name === 'BaselineLinearRegression',
    "6.2 getById() retrieves saved prediction record"
);

$predService->delete($testPred->id);
runTest($predService->getById($testPred->id) === null, "6.3 delete() removes test prediction");

// --- 7. AuthMiddleware Tests ---
echo "\n--- 7. AuthMiddleware Session Tests ---\n";
AuthMiddleware::startSession();
runTest(session_status() === PHP_SESSION_ACTIVE, "7.1 AuthMiddleware::startSession() activates secure session");
runTest(!AuthMiddleware::check(), "7.2 AuthMiddleware::check() returns false before login");

AuthMiddleware::login($admin);
runTest(AuthMiddleware::check(), "7.3 AuthMiddleware::login() sets active session");
runTest(AuthMiddleware::user()['email'] === 'admin@enervision.local', "7.4 AuthMiddleware::user() returns authenticated user array");

AuthMiddleware::logout();
runTest(!AuthMiddleware::check(), "7.5 AuthMiddleware::logout() clears user session");

// --- 8. Week 8 Dashboard Analytics Tests ---
echo "\n--- 8. Week 8 Dashboard Analytics Tests ---\n";
$availYears = $energyService->getAvailableYears();
runTest(in_array(2016, $availYears, true) && in_array(2017, $availYears, true), "8.1 getAvailableYears() returns [2016, 2017]");

$analytics = $energyService->getDashboardAnalytics();
runTest($analytics['summary']['total_records'] === 24, "8.2 getDashboardAnalytics() returns 24 records");
runTest((float)$analytics['summary']['total_consumption_kwh'] === 11475365.26, "8.3 total_consumption_kwh matches BDG2 baseline (11,475,365.26 kWh)");
runTest($analytics['summary']['min_record']['year'] === 2017 && $analytics['summary']['min_record']['month'] === 12, "8.4 min_record identifies Dec 2017 trough");
runTest($analytics['summary']['max_record']['year'] === 2016 && $analytics['summary']['max_record']['month'] === 7, "8.5 max_record identifies Jul 2016 peak");
runTest(count($analytics['timeline']) === 24, "8.6 timeline contains 24 chronological points");
runTest(isset($analytics['monthly_comparison']['datasets']['2016']) && count($analytics['monthly_comparison']['datasets']['2016']) === 12, "8.7 monthly_comparison contains 12-month series for 2016");

$filtered2016 = $energyService->getDashboardAnalytics(['year' => 2016]);
runTest($filtered2016['summary']['total_records'] === 12, "8.8 getDashboardAnalytics(year=2016) filters to 12 records");

// --- Final Summary ---
echo "\n======================================================\n";
echo " Test Results: {$testsPassed} Passed, {$testsFailed} Failed\n";
echo "======================================================\n";

if ($testsFailed > 0) {
    exit(1);
}
exit(0);
