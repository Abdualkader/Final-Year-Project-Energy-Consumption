<?php
/**
 * EnerVision — CSV Import Service
 *
 * Implements secure, transaction-safe, and thoroughly validated CSV ingestion
 * for building electricity consumption records.
 *
 * Capabilities:
 * - MIME type and extension validation (.csv)
 * - File size guard (default max 5MB)
 * - CSV header inspection and alias resolution
 * - Row-by-row validation (types, boundaries, date formats, non-negative numbers)
 * - In-batch duplicate detection & MySQL database unique constraint pre-checking
 * - Configurable transaction handling:
 *     * 'all_or_nothing': Rejects entire batch and rolls back if ANY error or duplicate is found
 *     * 'skip_invalid': Imports all valid rows inside a single transaction; records invalid/duplicate rows in audit log
 * - Granular audit summary output with row numbers, affected fields, and exact causes
 * - Zero modification of raw project data (data/raw/)
 */

declare(strict_types=1);

require_once __DIR__ . '/../config/database.php';
require_once __DIR__ . '/../models/EnergyData.php';
require_once __DIR__ . '/../utils/validation.php';

class CsvImportService
{
    private PDO $pdo;
    private int $maxFileSizeBytes;

    // Allowed MIME types for uploaded CSV files
    private const ALLOWED_MIME_TYPES = [
        'text/csv',
        'text/plain',
        'application/csv',
        'text/comma-separated-values',
        'application/vnd.ms-excel',
        'text/x-csv',
        'application/octet-stream', // Fallback for various OS/browser upload headers
    ];

    public function __construct(?PDO $pdo = null, int $maxFileSizeBytes = 5242880) // 5 MB default
    {
        $this->pdo = $pdo ?? Database::getConnection();
        $this->maxFileSizeBytes = $maxFileSizeBytes;
    }

    /**
     * Import energy records from an HTTP multipart $_FILES upload array.
     *
     * @param array<string, mixed> $file Uploaded file info from $_FILES['file']
     * @param string $mode 'all_or_nothing' | 'skip_invalid'
     * @return array<string, mixed> Comprehensive validation and import audit summary
     * @throws InvalidArgumentException On security or file upload failure
     */
    public function importFromUpload(array $file, string $mode = 'all_or_nothing'): array
    {
        // 1. Verify upload error code
        if (!isset($file['error']) || is_array($file['error'])) {
            throw new InvalidArgumentException('Invalid file upload parameters received.');
        }

        switch ($file['error']) {
            case UPLOAD_ERR_OK:
                break;
            case UPLOAD_ERR_NO_FILE:
                throw new InvalidArgumentException('No file was uploaded. Please select a CSV file.');
            case UPLOAD_ERR_INI_SIZE:
            case UPLOAD_ERR_FORM_SIZE:
                throw new InvalidArgumentException('Uploaded file exceeds maximum server file size limit.');
            default:
                throw new InvalidArgumentException('File upload failed due to server error (Code: ' . $file['error'] . ').');
        }

        // 2. Validate file size
        $fileSize = (int)($file['size'] ?? 0);
        if ($fileSize <= 0) {
            throw new InvalidArgumentException('Uploaded file is empty.');
        }
        if ($fileSize > $this->maxFileSizeBytes) {
            $maxMb = round($this->maxFileSizeBytes / 1048576, 1);
            throw new InvalidArgumentException("Uploaded file exceeds the maximum allowed size of {$maxMb} MB.");
        }

        // 3. Validate file extension
        $originalName = (string)($file['name'] ?? '');
        $extension = strtolower(pathinfo($originalName, PATHINFO_EXTENSION));
        if ($extension !== 'csv') {
            throw new InvalidArgumentException("Invalid file format. Only '.csv' files are accepted (received: .{$extension}).");
        }

        // 4. Validate MIME type
        $tmpPath = (string)($file['tmp_name'] ?? '');
        if (!is_uploaded_file($tmpPath)) {
            // For unit testing environments where files are simulated
            if (!file_exists($tmpPath)) {
                throw new InvalidArgumentException('Uploaded temporary file does not exist on disk.');
            }
        }

        $finfo = finfo_open(FILEINFO_MIME_TYPE);
        $detectedMime = $finfo ? finfo_file($finfo, $tmpPath) : mime_content_type($tmpPath);
        if ($finfo) {
            finfo_close($finfo);
        }

        if ($detectedMime && !in_array(strtolower($detectedMime), self::ALLOWED_MIME_TYPES, true)) {
            throw new InvalidArgumentException("Disallowed MIME type: '{$detectedMime}'. Uploaded file must be a standard CSV document.");
        }

        return $this->processCsvFile($tmpPath, $mode, $originalName);
    }

    /**
     * Import energy records from an existing local CSV file path.
     * Useful for automated integration testing, seeding, and batch CLI tasks.
     *
     * @param string $filePath Absolute or relative path to CSV file
     * @param string $mode 'all_or_nothing' | 'skip_invalid'
     * @return array<string, mixed> Comprehensive validation and import audit summary
     */
    public function importFromFile(string $filePath, string $mode = 'all_or_nothing'): array
    {
        if (!file_exists($filePath) || !is_readable($filePath)) {
            throw new InvalidArgumentException("CSV file at '{$filePath}' does not exist or is not readable.");
        }

        $fileSize = filesize($filePath);
        if ($fileSize <= 0) {
            throw new InvalidArgumentException('CSV file is empty.');
        }
        if ($fileSize > $this->maxFileSizeBytes) {
            $maxMb = round($this->maxFileSizeBytes / 1048576, 1);
            throw new InvalidArgumentException("CSV file exceeds the maximum allowed size of {$maxMb} MB.");
        }

        $extension = strtolower(pathinfo($filePath, PATHINFO_EXTENSION));
        if ($extension !== 'csv') {
            throw new InvalidArgumentException("File extension must be .csv (received: .{$extension}).");
        }

        return $this->processCsvFile($filePath, $mode, basename($filePath));
    }

    /**
     * Parse, validate, and persist records from a CSV file handle.
     *
     * @param string $filePath Path to readable CSV
     * @param string $mode 'all_or_nothing' | 'skip_invalid'
     * @param string $originalFilename Display name of file
     * @return array<string, mixed>
     */
    private function processCsvFile(string $filePath, string $mode, string $originalFilename): array
    {
        $mode = strtolower(trim($mode));
        if (!in_array($mode, ['all_or_nothing', 'skip_invalid'], true)) {
            $mode = 'all_or_nothing';
        }

        $handle = fopen($filePath, 'r');
        if ($handle === false) {
            throw new RuntimeException("Failed to open CSV stream for file '{$originalFilename}'.");
        }

        try {
            // 1. Read and sanitize header row
            $rawHeader = fgetcsv($handle);
            if ($rawHeader === false || empty($rawHeader)) {
                throw new InvalidArgumentException("The CSV file '{$originalFilename}' has no header row or is empty.");
            }

            // Strip UTF-8 BOM if present on first column
            $rawHeader[0] = preg_replace('/^\xEF\xBB\xBF/', '', (string)$rawHeader[0]);

            $headers = [];
            foreach ($rawHeader as $idx => $col) {
                $cleaned = strtolower(trim((string)$col));
                $cleaned = str_replace([' ', '-'], '_', $cleaned);
                $headers[$idx] = $cleaned;
            }

            // 2. Validate essential columns
            $hasYear = in_array('year', $headers, true);
            $hasMonth = in_array('month', $headers, true);
            $hasDate = in_array('date', $headers, true) || in_array('record_date', $headers, true);
            $hasConsumption = in_array('consumption_kwh', $headers, true) || in_array('consumption', $headers, true);

            if (!$hasConsumption || (!($hasYear && $hasMonth) && !$hasDate)) {
                throw new InvalidArgumentException(
                    "CSV header validation failed. Required columns missing. " .
                    "CSV must contain 'consumption_kwh' (or 'consumption') and either ('year' + 'month') or 'date'."
                );
            }

            // Build header-to-index mapping
            $headerMap = array_flip($headers);

            // Audit counters and state collections
            $totalRowsRead = 0;
            $emptyRowsCount = 0;
            $invalidCount = 0;
            $duplicateCount = 0;
            $validRecords = [];
            $errors = [];
            $seenInBatch = []; // Set of "building_id|meter_id|year|month"

            // Pre-fetch all existing DB records to check duplicates efficiently
            $existingDbRecords = $this->fetchExistingRecordsLookup();

            // 3. Process data rows line by line
            $lineIndex = 1; // 1 was header
            while (($row = fgetcsv($handle)) !== false) {
                $lineIndex++;

                // Skip blank or completely empty lines
                if (empty($row) || (count($row) === 1 && ($row[0] === null || trim((string)$row[0]) === ''))) {
                    $emptyRowsCount++;
                    continue;
                }

                $totalRowsRead++;
                $rowErrors = [];

                // Extract fields safely
                $rawDate = $this->getColValue($row, $headerMap, ['date', 'record_date']);
                $rawYear = $this->getColValue($row, $headerMap, ['year']);
                $rawMonth = $this->getColValue($row, $headerMap, ['month']);
                $rawMonthName = $this->getColValue($row, $headerMap, ['month_name']);
                $rawConsumption = $this->getColValue($row, $headerMap, ['consumption_kwh', 'consumption']);
                $rawBuilding = $this->getColValue($row, $headerMap, ['building_id']);
                $rawMeter = $this->getColValue($row, $headerMap, ['meter_id']);
                $rawMeanHourly = $this->getColValue($row, $headerMap, ['mean_hourly_kwh', 'mean_hourly']);
                $rawPeakDemand = $this->getColValue($row, $headerMap, ['peak_demand_kwh', 'peak_demand', 'peak_kw']);
                $rawMinHourly = $this->getColValue($row, $headerMap, ['min_hourly_kwh', 'min_hourly']);
                $rawStdHourly = $this->getColValue($row, $headerMap, ['std_hourly_kwh', 'std_hourly']);
                $rawHours = $this->getColValue($row, $headerMap, ['hours_count', 'hours']);
                $rawTimeIndex = $this->getColValue($row, $headerMap, ['time_index']);

                // Target Building & Meter (defaults to project scope if omitted)
                $buildingId = !empty($rawBuilding) ? trim((string)$rawBuilding) : DEFAULT_BUILDING_ID;
                $meterId = !empty($rawMeter) ? trim((string)$rawMeter) : DEFAULT_METER_ID;

                // Resolve Year and Month
                $year = null;
                $month = null;
                $recordDate = null;

                if ($rawYear !== null && $rawYear !== '' && $rawMonth !== null && $rawMonth !== '') {
                    if (!filter_var($rawYear, FILTER_VALIDATE_INT) || (int)$rawYear < 2000 || (int)$rawYear > 2100) {
                        $rowErrors[] = ['field' => 'year', 'message' => "Year '{$rawYear}' is invalid. Must be an integer between 2000 and 2100."];
                    } else {
                        $year = (int)$rawYear;
                    }

                    $parsedMonth = $this->parseMonthValue($rawMonth);
                    if ($parsedMonth === null) {
                        $rowErrors[] = ['field' => 'month', 'message' => "Month '{$rawMonth}' is invalid. Must be 1–12 or month name."];
                    } else {
                        $month = $parsedMonth;
                    }

                    if ($year !== null && $month !== null) {
                        $recordDate = sprintf('%04d-%02d-01', $year, $month);
                    }
                } elseif ($rawDate !== null && $rawDate !== '') {
                    $dt = DateTime::createFromFormat('Y-m-d', trim((string)$rawDate));
                    if (!$dt) {
                        $dt = DateTime::createFromFormat('Y-m', trim((string)$rawDate));
                    }
                    if (!$dt) {
                        $rowErrors[] = ['field' => 'date', 'message' => "Date '{$rawDate}' is invalid. Must be YYYY-MM-DD or YYYY-MM."];
                    } else {
                        $year = (int)$dt->format('Y');
                        $month = (int)$dt->format('n');
                        $recordDate = sprintf('%04d-%02d-01', $year, $month);
                    }
                } else {
                    $rowErrors[] = ['field' => 'period', 'message' => 'Missing date or year/month values.'];
                }

                // Validate Consumption (kWh)
                $consumptionKwh = null;
                if ($rawConsumption === null || trim((string)$rawConsumption) === '') {
                    $rowErrors[] = ['field' => 'consumption_kwh', 'message' => 'Energy consumption (kWh) is required.'];
                } elseif (!is_numeric($rawConsumption)) {
                    $rowErrors[] = ['field' => 'consumption_kwh', 'message' => "Consumption '{$rawConsumption}' must be a numeric value."];
                } else {
                    $cVal = (float)$rawConsumption;
                    if ($cVal < 0.0) {
                        $rowErrors[] = ['field' => 'consumption_kwh', 'message' => "Consumption cannot be negative ({$cVal} kWh)."];
                    } elseif ($cVal > 10000000.0) {
                        $rowErrors[] = ['field' => 'consumption_kwh', 'message' => "Consumption ({$cVal} kWh) exceeds realistic threshold (10,000,000 kWh)."];
                    } else {
                        $consumptionKwh = round($cVal, 3);
                    }
                }

                // Optional Numeric Fields
                $meanHourly = $this->validateOptionalNumeric($rawMeanHourly, 'mean_hourly_kwh', 0.0, 100000.0, $rowErrors);
                $peakDemand = $this->validateOptionalNumeric($rawPeakDemand, 'peak_demand_kwh', 0.0, 100000.0, $rowErrors);
                $minHourly = $this->validateOptionalNumeric($rawMinHourly, 'min_hourly_kwh', 0.0, 100000.0, $rowErrors);
                $stdHourly = $this->validateOptionalNumeric($rawStdHourly, 'std_hourly_kwh', 0.0, 100000.0, $rowErrors);
                $hoursCount = $this->validateOptionalInt($rawHours, 'hours_count', 1, 744, $rowErrors);
                $timeIndex = $this->validateOptionalInt($rawTimeIndex, 'time_index', 1, 1000, $rowErrors);

                // If year, month, and date are valid, calculate defaults if omitted
                if ($year !== null && $month !== null && $recordDate !== null && $consumptionKwh !== null) {
                    $daysInMonth = (int)date('t', strtotime($recordDate));
                    if ($hoursCount === null) {
                        $hoursCount = $daysInMonth * 24;
                    }
                    if ($meanHourly === null) {
                        $meanHourly = round($consumptionKwh / max(1, $hoursCount), 3);
                    }
                    if ($timeIndex === null) {
                        $timeIndex = max(1, ($year - 2016) * 12 + $month);
                    }

                    // Duplicate check 1: In-batch duplicate
                    $batchKey = "{$buildingId}|{$meterId}|{$year}|{$month}";
                    if (isset($seenInBatch[$batchKey])) {
                        $rowErrors[] = [
                            'field' => 'duplicate',
                            'message' => "Duplicate entry within CSV file for {$buildingId} / {$meterId} in {$year}-" . sprintf('%02d', $month) . " (conflicts with row {$seenInBatch[$batchKey]})."
                        ];
                        $duplicateCount++;
                    } else {
                        $seenInBatch[$batchKey] = $lineIndex;
                    }

                    // Duplicate check 2: Existing database record duplicate
                    if (isset($existingDbRecords[$batchKey])) {
                        $rowErrors[] = [
                            'field' => 'duplicate',
                            'message' => "Record already exists in database for {$buildingId} / {$meterId} in {$year}-" . sprintf('%02d', $month) . " (DB ID: #{$existingDbRecords[$batchKey]})."
                        ];
                        $duplicateCount++;
                    }
                }

                // If this row contains errors, log them
                if (!empty($rowErrors)) {
                    $invalidCount++;
                    foreach ($rowErrors as $err) {
                        $errors[] = [
                            'row'     => $lineIndex,
                            'field'   => $err['field'],
                            'message' => $err['message'],
                            'raw'     => implode(', ', array_slice($row, 0, 6))
                        ];
                    }
                } else {
                    // Valid record ready for persistence
                    $validRecords[] = [
                        'building_id'     => $buildingId,
                        'meter_id'        => $meterId,
                        'record_date'     => $recordDate,
                        'month'           => $month,
                        'year'            => $year,
                        'consumption_kwh' => $consumptionKwh,
                        'mean_hourly_kwh' => $meanHourly,
                        'peak_demand_kwh' => $peakDemand,
                        'min_hourly_kwh'  => $minHourly,
                        'std_hourly_kwh'  => $stdHourly,
                        'hours_count'     => $hoursCount,
                        'time_index'      => $timeIndex,
                    ];
                }
            }

            fclose($handle);
            $handle = null;

            // 4. Transaction Safety & Database Execution
            $importedCount = 0;
            $importedIds = [];

            if ($mode === 'all_or_nothing') {
                if (count($errors) > 0) {
                    // Rejection: do NOT insert anything
                    return [
                        'success'           => false,
                        'status'            => 'rejected',
                        'mode'              => $mode,
                        'filename'          => $originalFilename,
                        'total_rows_read'   => $totalRowsRead,
                        'valid_rows'        => count($validRecords),
                        'imported_rows'     => 0,
                        'invalid_rows'      => $invalidCount,
                        'duplicate_rows'    => $duplicateCount,
                        'empty_rows'        => $emptyRowsCount,
                        'errors'            => $errors,
                        'imported_ids'      => [],
                        'message'           => sprintf(
                            "CSV Import Rejected. Found %d issue(s) across %d rows. In 'all_or_nothing' mode, no rows were inserted.",
                            count($errors),
                            $invalidCount
                        ),
                    ];
                }

                // All valid! Execute transaction insert
                if (count($validRecords) > 0) {
                    $importedIds = $this->executeBatchInsertTransaction($validRecords);
                    $importedCount = count($importedIds);
                }

                return [
                    'success'           => true,
                    'status'            => 'completed',
                    'mode'              => $mode,
                    'filename'          => $originalFilename,
                    'total_rows_read'   => $totalRowsRead,
                    'valid_rows'        => count($validRecords),
                    'imported_rows'     => $importedCount,
                    'invalid_rows'      => 0,
                    'duplicate_rows'    => 0,
                    'empty_rows'        => $emptyRowsCount,
                    'errors'            => [],
                    'imported_ids'      => $importedIds,
                    'message'           => sprintf(
                        "Successfully imported all %d energy consumption records into the database.",
                        $importedCount
                    ),
                ];
            } else {
                // 'skip_invalid' mode: Import all valid rows in transaction; log invalid
                if (count($validRecords) > 0) {
                    $importedIds = $this->executeBatchInsertTransaction($validRecords);
                    $importedCount = count($importedIds);
                }

                $isFullySuccess = count($errors) === 0;

                return [
                    'success'           => $importedCount > 0 || $totalRowsRead === 0,
                    'status'            => $isFullySuccess ? 'completed' : 'partial',
                    'mode'              => $mode,
                    'filename'          => $originalFilename,
                    'total_rows_read'   => $totalRowsRead,
                    'valid_rows'        => count($validRecords),
                    'imported_rows'     => $importedCount,
                    'invalid_rows'      => $invalidCount,
                    'duplicate_rows'    => $duplicateCount,
                    'empty_rows'        => $emptyRowsCount,
                    'errors'            => $errors,
                    'imported_ids'      => $importedIds,
                    'message'           => sprintf(
                        "Imported %d valid record(s). Skipped %d invalid or duplicate record(s).",
                        $importedCount,
                        $invalidCount
                    ),
                ];
            }

        } finally {
            if (is_resource($handle)) {
                fclose($handle);
            }
        }
    }

    /**
     * Executes batch insertion wrapped strictly in a PDO database transaction.
     *
     * @param array<int, array<string, mixed>> $records
     * @return array<int, int> Inserted primary key IDs
     * @throws RuntimeException If SQL execution fails (triggers automatic rollback)
     */
    private function executeBatchInsertTransaction(array $records): array
    {
        $this->pdo->beginTransaction();
        $insertedIds = [];

        try {
            $sql = '
                INSERT INTO energy_data (
                    building_id, meter_id, record_date, month, year,
                    consumption_kwh, mean_hourly_kwh, peak_demand_kwh, min_hourly_kwh,
                    std_hourly_kwh, hours_count, time_index
                ) VALUES (
                    :building_id, :meter_id, :record_date, :month, :year,
                    :consumption_kwh, :mean_hourly_kwh, :peak_demand_kwh, :min_hourly_kwh,
                    :std_hourly_kwh, :hours_count, :time_index
                )
            ';
            $stmt = $this->pdo->prepare($sql);

            foreach ($records as $r) {
                $stmt->execute([
                    ':building_id'     => $r['building_id'],
                    ':meter_id'        => $r['meter_id'],
                    ':record_date'     => $r['record_date'],
                    ':month'           => $r['month'],
                    ':year'            => $r['year'],
                    ':consumption_kwh' => $r['consumption_kwh'],
                    ':mean_hourly_kwh' => $r['mean_hourly_kwh'],
                    ':peak_demand_kwh' => $r['peak_demand_kwh'],
                    ':min_hourly_kwh'  => $r['min_hourly_kwh'],
                    ':std_hourly_kwh'  => $r['std_hourly_kwh'],
                    ':hours_count'     => $r['hours_count'],
                    ':time_index'      => $r['time_index'],
                ]);
                $insertedIds[] = (int)$this->pdo->lastInsertId();
            }

            $this->pdo->commit();
            return $insertedIds;

        } catch (Throwable $e) {
            if ($this->pdo->inTransaction()) {
                $this->pdo->rollBack();
            }
            error_log('[EnerVision CSV Transaction Failed] ' . $e->getMessage());
            throw new RuntimeException("Database transaction failed during CSV batch insert: " . $e->getMessage(), 0, $e);
        }
    }

    /**
     * Pre-load lookup dictionary of existing energy records in database
     * to avoid issuing N queries for duplicate checking.
     *
     * @return array<string, int> Map of "building_id|meter_id|year|month" => record_id
     */
    private function fetchExistingRecordsLookup(): array
    {
        $stmt = $this->pdo->query('SELECT id, building_id, meter_id, year, month FROM energy_data');
        $lookup = [];
        while ($row = $stmt->fetch()) {
            $key = "{$row['building_id']}|{$row['meter_id']}|{$row['year']}|{$row['month']}";
            $lookup[$key] = (int)$row['id'];
        }
        return $lookup;
    }

    /**
     * Retrieve column value from row given possible header alias names.
     */
    private function getColValue(array $row, array $headerMap, array $possibleNames): ?string
    {
        foreach ($possibleNames as $name) {
            if (isset($headerMap[$name])) {
                $val = $row[$headerMap[$name]] ?? null;
                return $val !== null ? trim((string)$val) : null;
            }
        }
        return null;
    }

    /**
     * Parse month from integer, numeric string, or English month name.
     */
    private function parseMonthValue(mixed $val): ?int
    {
        if ($val === null || $val === '') {
            return null;
        }

        if (filter_var($val, FILTER_VALIDATE_INT) !== false) {
            $m = (int)$val;
            return ($m >= 1 && $m <= 12) ? $m : null;
        }

        $str = strtolower(trim((string)$val));
        $months = [
            'january' => 1, 'jan' => 1,
            'february' => 2, 'feb' => 2,
            'march' => 3, 'mar' => 3,
            'april' => 4, 'apr' => 4,
            'may' => 5,
            'june' => 6, 'jun' => 6,
            'july' => 7, 'jul' => 7,
            'august' => 8, 'aug' => 8,
            'september' => 9, 'sep' => 9, 'sept' => 9,
            'october' => 10, 'oct' => 10,
            'november' => 11, 'nov' => 11,
            'december' => 12, 'dec' => 12,
        ];

        return $months[$str] ?? null;
    }

    /**
     * Validate an optional numeric floating-point column.
     */
    private function validateOptionalNumeric(?string $val, string $fieldName, float $min, float $max, array &$errors): ?float
    {
        if ($val === null || $val === '') {
            return null;
        }
        if (!is_numeric($val)) {
            $errors[] = ['field' => $fieldName, 'message' => "Value '{$val}' for '{$fieldName}' must be numeric."];
            return null;
        }
        $fVal = (float)$val;
        if ($fVal < $min || $fVal > $max) {
            $errors[] = ['field' => $fieldName, 'message' => "Value {$fVal} for '{$fieldName}' must be between {$min} and {$max}."];
            return null;
        }
        return round($fVal, 3);
    }

    /**
     * Validate an optional integer column.
     */
    private function validateOptionalInt(?string $val, string $fieldName, int $min, int $max, array &$errors): ?int
    {
        if ($val === null || $val === '') {
            return null;
        }
        if (!filter_var($val, FILTER_VALIDATE_INT)) {
            $errors[] = ['field' => $fieldName, 'message' => "Value '{$val}' for '{$fieldName}' must be an integer."];
            return null;
        }
        $iVal = (int)$val;
        if ($iVal < $min || $iVal > $max) {
            $errors[] = ['field' => $fieldName, 'message' => "Value {$iVal} for '{$fieldName}' must be between {$min} and {$max}."];
            return null;
        }
        return $iVal;
    }
}
