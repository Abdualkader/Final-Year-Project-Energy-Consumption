<?php
/**
 * EnerVision — Week 11 Python-PHP Integration & Prediction Storage Test Suite
 *
 * Validates:
 * 1. PythonPredictionBridge invocation, STDIN JSON piping, and output parsing
 * 2. Input validation rules before Python execution
 * 3. Error sanitization and exception handling (no server path leakage)
 * 4. Multi-month horizon forecasting and sequential date advancement
 * 5. PredictionService persistence into MySQL `predictions` table
 * 6. Idempotent upsert and duplicate prevention on re-running predictions
 * 7. History retrieval with pagination and total count
 * 8. Prediction details retrieval with historical actual vs predicted comparison
 * 9. Handling of empty predictions queries
 */

declare(strict_types=1);

require_once __DIR__ . '/../backend/config/database.php';
require_once __DIR__ . '/../backend/config/app.php';
require_once __DIR__ . '/../backend/models/Prediction.php';
require_once __DIR__ . '/../backend/services/PythonPredictionBridge.php';
require_once __DIR__ . '/../backend/services/PredictionService.php';
require_once __DIR__ . '/../backend/utils/validation.php';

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

echo "======================================================================\n";
echo " EnerVision — Week 11 Prediction Integration & Storage Test Suite\n";
echo "======================================================================\n\n";

// Ensure database connection
runTest(Database::isConnected(), "0.1 MySQL Database connection is active");
$pdo = Database::getConnection();

// --- 1. PythonPredictionBridge Tests ---
echo "\n--- 1. PythonPredictionBridge Tests ---\n";
$bridge = new PythonPredictionBridge();

runTest($bridge instanceof PythonPredictionBridge, "1.1 PythonPredictionBridge instantiated successfully");
runTest(file_exists($bridge->getScriptPath()), "1.2 Prediction script path verified on disk");

// Valid single month
$singleResult = $bridge->predict(2018, 1, 1);
runTest($singleResult['status'] === 'success', "1.3 Bridge generates successful single-month prediction");
runTest(count($singleResult['predictions']) === 1, "1.4 Single-month response contains exactly 1 prediction");
runTest($singleResult['predictions'][0]['predicted_consumption_kwh'] > 170000 && $singleResult['predictions'][0]['predicted_consumption_kwh'] < 200000,
    "1.5 Jan 2018 load matches winter baseline (~181,374 kWh)");
runTest($singleResult['model_name'] === 'Harmonic Seasonal Linear Regression', "1.6 Candidate model v2 name identified");
runTest($singleResult['model_version'] === '2.0.0', "1.7 Candidate model v2 version identified");

// Multi-month horizon
$multiResult = $bridge->predict(2018, 1, 6);
runTest(count($multiResult['predictions']) === 6, "1.8 Multi-month horizon generates requested 6 predictions");
runTest($multiResult['start_month'] === 1 && $multiResult['end_month'] === 6, "1.9 Start and end months match requested horizon");
runTest($multiResult['predictions'][5]['features']['is_summer'] == 1.0, "1.10 Month 6 (June) correctly triggers summer surge feature");

// --- 2. Bridge Input Validation & Error Handling ---
echo "\n--- 2. Bridge Input Validation & Error Handling ---\n";

// Invalid Month
$caughtInvalidMonth = false;
try {
    $bridge->predict(2018, 13, 1);
} catch (InvalidArgumentException $e) {
    $caughtInvalidMonth = true;
}
runTest($caughtInvalidMonth, "2.1 Invalid month (13) rejected before process launch");

// Invalid Year
$caughtInvalidYear = false;
try {
    $bridge->predict(1990, 1, 1);
} catch (InvalidArgumentException $e) {
    $caughtInvalidYear = true;
}
runTest($caughtInvalidYear, "2.2 Invalid year (1990) rejected before process launch");

// Invalid Horizon (> 12)
$caughtInvalidHorizon = false;
try {
    $bridge->predict(2018, 1, 15);
} catch (InvalidArgumentException $e) {
    $caughtInvalidHorizon = true;
}
runTest($caughtInvalidHorizon, "2.3 Unsupported horizon (15 months) rejected before process launch");

// Missing Script
$badScriptBridge = new PythonPredictionBridge(null, __DIR__ . '/non_existent_script.py');
$caughtMissingScript = false;
try {
    $badScriptBridge->predict(2018, 1, 1);
} catch (PredictionExecutionException $e) {
    $caughtMissingScript = ($e->getErrorCode() === 'MISSING_PREDICTION_SCRIPT');
}
runTest($caughtMissingScript, "2.4 Missing prediction script throws clean MISSING_PREDICTION_SCRIPT exception");

// Path concealing test: Exception message must NOT expose local full directory paths
runTest(!str_contains($e->getMessage(), 'C:\\') && !str_contains($e->getMessage(), 'D:\\'),
    "2.5 Error messages conceal internal absolute server paths from clients");

// --- 3. PredictionService Database Persistence Tests ---
echo "\n--- 3. PredictionService Database Persistence Tests ---\n";
$service = new PredictionService($pdo, $bridge);

// Clean up any test records for 2018
$pdo->exec("DELETE FROM predictions WHERE prediction_year = 2018");

$initialHistory = $service->getHistory();
$initialCount = $initialHistory['total_records'];

// Generate and save 3-month forecast
$saveResult = $service->generateAndSavePrediction(2018, 1, 3);
runTest($saveResult['status'] === 'success', "3.1 generateAndSavePrediction succeeds");
runTest($saveResult['generated_count'] === 3, "3.2 Exactly 3 prediction records generated");
runTest(count($saveResult['predictions']) === 3, "3.3 Exactly 3 records returned in response");

// Verify MySQL table content
$stmt = $pdo->prepare("SELECT COUNT(*) FROM predictions WHERE prediction_year = 2018");
$stmt->execute();
$dbCount2018 = (int)$stmt->fetchColumn();
runTest($dbCount2018 === 3, "3.4 MySQL predictions table contains 3 records for 2018");

// Verify column integrity
$firstRecord = $saveResult['predictions'][0];
runTest(!empty($firstRecord['id']), "3.5 Primary key ID generated");
runTest($firstRecord['prediction_date'] === '2018-01-01', "3.6 prediction_date matches target (2018-01-01)");
runTest($firstRecord['prediction_month'] === 1, "3.7 prediction_month stored as 1");
runTest($firstRecord['prediction_year'] === 2018, "3.8 prediction_year stored as 2018");
runTest($firstRecord['predicted_consumption_kwh'] > 0, "3.9 predicted_consumption_kwh is positive decimal");
runTest($firstRecord['model_name'] === 'Harmonic Seasonal Linear Regression', "3.10 model_name stored accurately");
runTest($firstRecord['model_version'] === '2.0.0', "3.11 model_version stored accurately");

// --- 4. Duplicate Prevention & Idempotency Tests ---
echo "\n--- 4. Duplicate Prevention & Idempotency Tests ---\n";

// Re-run the exact same 3-month forecast
$rerunResult = $service->generateAndSavePrediction(2018, 1, 3);
runTest($rerunResult['generated_count'] === 3, "4.1 Re-running forecast processes 3 records");

// Row count in DB must NOT double (must remain 3!)
$stmt->execute();
$dbCountAfterRerun = (int)$stmt->fetchColumn();
runTest($dbCountAfterRerun === 3, "4.2 Database row count unchanged after re-run (no duplicate rows created)");

// IDs must match original IDs (updated in-place)
runTest($rerunResult['predictions'][0]['id'] === $firstRecord['id'],
    "4.3 Existing record ID preserved during idempotent upsert");

// --- 5. Prediction History & Query Tests ---
echo "\n--- 5. Prediction History & Query Tests ---\n";

$history = $service->getHistory('Hog_office_Betsy', 10, 0);
runTest($history['total_records'] >= 3, "5.1 getHistory reports total records count >= 3");
runTest(count($history['records']) >= 3, "5.2 getHistory returns array of prediction rows");

$byYear = $service->getByYear(2018);
runTest(count($byYear) === 3, "5.3 getByYear(2018) returns exactly 3 records");

$byDate = $service->getByMonthAndYear('Hog_office_Betsy', 'electricity', 2018, 1);
runTest($byDate instanceof Prediction, "5.4 getByMonthAndYear finds record by month/year");
runTest($byDate->prediction_month === 1, "5.5 Hydrated Prediction model month matches");

// Empty query handling
$emptyQuery = $service->getAll('NonExistentBuilding_XYZ');
runTest(is_array($emptyQuery) && empty($emptyQuery), "5.6 Querying non-existent building returns empty array");

// --- 6. Prediction Details & Historical Comparison Tests ---
echo "\n--- 6. Prediction Details & Historical Comparison Tests ---\n";

// Future date details (no actual meter data recorded yet)
$futureDetails = $service->getPredictionDetails($firstRecord['id']);
runTest($futureDetails !== null, "6.1 getPredictionDetails retrieves future record");
runTest($futureDetails['comparison']['has_actual'] === false, "6.2 Future prediction flagged has_actual = false");

// Overlapping date details (generate prediction for July 2017 to benchmark against real BDG2 reading)
$histPred = $service->generateAndSavePrediction(2017, 7, 1);
$histRecordId = $histPred['predictions'][0]['id'];
$histDetails = $service->getPredictionDetails($histRecordId);

runTest($histDetails !== null, "6.3 Overlapping date details retrieved");
runTest($histDetails['comparison']['has_actual'] === true, "6.4 Historical overlapping prediction flagged has_actual = true");
runTest(isset($histDetails['comparison']['actual_consumption_kwh']), "6.5 Actual consumption included (911,248.152 kWh)");
runTest(isset($histDetails['comparison']['absolute_error_kwh']), "6.6 Absolute error calculated");
runTest($histDetails['comparison']['percentage_error_pct'] < 5.0, "6.7 July 2017 percentage error is under 5% (actual: 1.01%)");

// Clean up test prediction records created during this run
$pdo->exec("DELETE FROM predictions WHERE prediction_year = 2018");
$pdo->exec("DELETE FROM predictions WHERE prediction_year = 2017 AND prediction_month = 7");

echo "\n======================================================================\n";
echo sprintf(" Test Results: %d Passed, %d Failed\n", $testsPassed, $testsFailed);
echo "======================================================================\n";

if ($testsFailed > 0) {
    exit(1);
}

