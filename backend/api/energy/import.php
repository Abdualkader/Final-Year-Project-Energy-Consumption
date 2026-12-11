<?php
/**
 * EnerVision API — CSV Energy Data Ingestion Endpoint
 *
 * POST /backend/api/energy/import.php
 *
 * Request Payload (multipart/form-data):
 * - file: Uploaded CSV file
 * - mode: (optional) 'all_or_nothing' (default) | 'skip_invalid'
 */

declare(strict_types=1);

require_once __DIR__ . '/../../config/database.php';
require_once __DIR__ . '/../../services/CsvImportService.php';
require_once __DIR__ . '/../../utils/response.php';
require_once __DIR__ . '/../../utils/validation.php';

if (($_SERVER['REQUEST_METHOD'] ?? 'GET') !== 'POST') {
    Response::error('Method Not Allowed. This endpoint accepts POST multipart/form-data requests only.', [], 405);
}

try {
    if (!isset($_FILES['file'])) {
        Response::error(
            'Missing uploaded file. Please select a valid CSV file using the form-data key "file".',
            ['file' => 'The file parameter is required.'],
            422
        );
    }

    $mode = !empty($_POST['mode']) ? (string)$_POST['mode'] : 'all_or_nothing';

    $importService = new CsvImportService();
    $summary = $importService->importFromUpload($_FILES['file'], $mode);

    if ($summary['success'] === true) {
        $statusCode = ($summary['imported_rows'] > 0) ? 201 : 200;
        Response::success($summary, $summary['message'], $statusCode);
    } else {
        Response::error($summary['message'], $summary, 422);
    }

} catch (InvalidArgumentException $e) {
    Response::error($e->getMessage(), ['validation' => $e->getMessage()], 422);
} catch (Throwable $e) {
    error_log('[EnerVision CSV API Error] ' . $e->getMessage());
    Response::error(
        'CSV Import failed due to an internal server error. Please consult server logs.',
        ['error_type' => 'InternalServerError'],
        500
    );
}
