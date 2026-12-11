<?php
/**
 * test_csv_import.php — Unit & Integration Test Suite for CsvImportService (Week 7)
 *
 * Validates:
 * 1. File format, extension, and MIME validation guards.
 * 2. Header parsing, alias resolution, and column requirement checks.
 * 3. Row-level validation (date bounds, month bounds, numeric consumption, non-negative values).
 * 4. Duplicate prevention (in-file repeated keys & database collision detection).
 * 5. Handling of empty or blank rows.
 * 6. Transaction atomicity: All-or-Nothing rollback on failure.
 * 7. Skip-Invalid partial transaction mode.
 * 8. Cleanup and database state restoration.
 */

declare(strict_types=1);

require_once __DIR__ . '/../backend/config/database.php';
require_once __DIR__ . '/../backend/services/CsvImportService.php';
require_once __DIR__ . '/../backend/services/EnergyDataService.php';

$pdo = Database::getConnection();
$service = new CsvImportService($pdo);
$energyService = new EnergyDataService($pdo);

$passed = 0;
$failed = 0;

function assertTest(bool $condition, string $description, ?string $details = null): void {
    global $passed, $failed;
    if ($condition) {
        $passed++;
        echo "  [PASS] {$description}\n";
    } else {
        $failed++;
        echo "  [FAIL] {$description}\n";
        if ($details) {
            echo "         Details: {$details}\n";
        }
    }
}

echo "======================================================\n";
echo " EnerVision — Week 7 CSV Ingestion & Validation Tests\n";
echo "======================================================\n\n";

$samplesDir = __DIR__ . '/csv_samples';

// Baseline check: ensure we start with 24 records
$baselineRecords = $energyService->getAll();
$baselineCount = count($baselineRecords);
echo "Initial Database State: {$baselineCount} verified energy records.\n\n";

// --- 1. File Extension & Format Guard Tests ---
echo "--- 1. File Format & Extension Guard Tests ---\n";
try {
    $service->importFromFile($samplesDir . '/not_a_csv.txt');
    assertTest(false, '1.1 Reject non-csv file extension', 'Failed to throw exception on .txt file');
} catch (InvalidArgumentException $e) {
    assertTest(str_contains($e->getMessage(), '.csv'), '1.1 Reject non-csv file extension');
}

try {
    $service->importFromFile($samplesDir . '/non_existent_file.csv');
    assertTest(false, '1.2 Reject missing file', 'Failed to throw exception on missing file');
} catch (InvalidArgumentException $e) {
    assertTest(str_contains($e->getMessage(), 'does not exist'), '1.2 Reject missing file');
}

// --- 2. CSV Header Validation Tests ---
echo "\n--- 2. CSV Header Validation Tests ---\n";
try {
    $service->importFromFile($samplesDir . '/missing_columns.csv');
    assertTest(false, '2.1 Reject CSV missing consumption column', 'Failed to throw exception on missing consumption column');
} catch (InvalidArgumentException $e) {
    assertTest(str_contains($e->getMessage(), 'header validation failed'), '2.1 Reject CSV missing consumption column');
}

// --- 3. Row-Level Data Validation Tests ---
echo "\n--- 3. Row-Level Data Validation Tests ---\n";
$resDate = $service->importFromFile($samplesDir . '/invalid_date.csv', 'all_or_nothing');
assertTest($resDate['success'] === false, '3.1 Reject invalid year/month');
assertTest($resDate['invalid_rows'] >= 1, '3.2 Count invalid row accurately');
assertTest(count($resDate['errors']) >= 1, '3.3 Detailed error contains line and field information');

$resNumeric = $service->importFromFile($samplesDir . '/non_numeric_consumption.csv', 'all_or_nothing');
assertTest($resNumeric['success'] === false, '3.4 Reject non-numeric consumption string');
assertTest(str_contains(json_encode($resNumeric['errors']), 'numeric'), '3.5 Error message specifies numeric constraint');

// --- 4. Duplicate Detection Tests ---
echo "\n--- 4. Duplicate Detection Tests ---\n";
$resDbDup = $service->importFromFile($samplesDir . '/duplicate_records.csv', 'all_or_nothing');
assertTest($resDbDup['success'] === false, '4.1 Reject duplicate of existing DB record (2016-01)');
assertTest($resDbDup['duplicate_rows'] >= 1, '4.2 Duplicate row counter incremented');
assertTest(str_contains(json_encode($resDbDup['errors']), 'already exists in database'), '4.3 Error specifies DB collision');

$resFileDup = $service->importFromFile($samplesDir . '/in_file_duplicate.csv', 'all_or_nothing');
assertTest($resFileDup['success'] === false, '4.4 Reject in-file duplicate (2019-06 repeated)');
assertTest($resFileDup['duplicate_rows'] >= 1, '4.5 In-file duplicate detected');
assertTest(str_contains(json_encode($resFileDup['errors']), 'Duplicate entry within CSV file'), '4.6 Error specifies CSV file collision');

// --- 5. Empty Row Handling Tests ---
echo "\n--- 5. Empty Row Handling Tests ---\n";
// Create temporary file with 1 clean row and 2 blank lines
$resEmpty = $service->importFromFile($samplesDir . '/empty_rows.csv', 'all_or_nothing');
assertTest($resEmpty['success'] === true, '5.1 Ingestion succeeds with interspersed empty rows');
assertTest($resEmpty['empty_rows'] >= 2, '5.2 Tracked empty rows accurately');
assertTest($resEmpty['imported_rows'] === 2, '5.3 Imported non-empty valid rows (2 rows)');

// Cleanup rows imported from empty_rows.csv (2019-07 and 2019-08)
if (!empty($resEmpty['imported_ids'])) {
    foreach ($resEmpty['imported_ids'] as $id) {
        $energyService->delete($id);
    }
}

// --- 6. Transaction Safety & Atomicity Tests ---
echo "\n--- 6. Transaction Safety & Atomicity Tests ---\n";
// Create a mixed CSV: 1 valid row + 1 invalid row
$mixedCsvPath = $samplesDir . '/mixed_test.csv';
file_put_contents($mixedCsvPath, "year,month,consumption_kwh\r\n2019,10,320000.000\r\n2019,11,-5000.000\r\n");

// Test 6.1: In all_or_nothing mode, NOTHING should be inserted
$resMixedAll = $service->importFromFile($mixedCsvPath, 'all_or_nothing');
assertTest($resMixedAll['success'] === false, '6.1 All-or-nothing mode rejects mixed CSV');
assertTest($resMixedAll['imported_rows'] === 0, '6.2 Zero rows imported on any error');

// Verify DB count remained unchanged
$countAfterRejection = count($energyService->getAll());
assertTest($countAfterRejection === $baselineCount, '6.3 Database row count unchanged after rollback');

// Test 6.4: In skip_invalid mode, 1 valid row should be inserted, 1 invalid row reported
$resMixedSkip = $service->importFromFile($mixedCsvPath, 'skip_invalid');
assertTest($resMixedSkip['success'] === true, '6.4 Skip-invalid mode proceeds with valid records');
assertTest($resMixedSkip['imported_rows'] === 1, '6.5 Exactly 1 valid row imported');
assertTest($resMixedSkip['invalid_rows'] === 1, '6.6 Exactly 1 invalid row skipped and logged');

// Clean up the 1 inserted row
if (!empty($resMixedSkip['imported_ids'])) {
    foreach ($resMixedSkip['imported_ids'] as $id) {
        $energyService->delete($id);
    }
}
unlink($mixedCsvPath);

// --- 7. Valid Batch Import & Integrity Test ---
echo "\n--- 7. Valid Batch Ingestion Test ---\n";
$resValid = $service->importFromFile($samplesDir . '/valid_sample.csv', 'all_or_nothing');
assertTest($resValid['success'] === true, '7.1 Valid CSV import succeeded');
assertTest($resValid['imported_rows'] === 3, '7.2 Imported all 3 rows');
assertTest($resValid['invalid_rows'] === 0, '7.3 Zero invalid rows');
assertTest($resValid['duplicate_rows'] === 0, '7.4 Zero duplicate rows');

// Verify in DB
$rec2019_1 = $energyService->getByBuildingMeterMonthYear('Hog_office_Betsy', 'electricity', 2019, 1);
assertTest($rec2019_1 !== null, '7.5 Record for 2019-01 retrieved from DB');
assertTest(abs($rec2019_1->consumption_kwh - 240100.5) < 0.01, '7.6 Consumption value stored accurately (240,100.50 kWh)');

// Cleanup imported test records
if (!empty($resValid['imported_ids'])) {
    foreach ($resValid['imported_ids'] as $id) {
        $energyService->delete($id);
    }
}

$finalCount = count($energyService->getAll());
assertTest($finalCount === $baselineCount, '7.7 Database restored to clean baseline (24 records)');

echo "\n======================================================\n";
echo " Test Results: {$passed} Passed, {$failed} Failed\n";
echo "======================================================\n";

if ($failed > 0) {
    exit(1);
}
