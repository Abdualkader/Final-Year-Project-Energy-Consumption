<?php
/**
 * EnerVision API — Create Energy Record
 *
 * POST /backend/api/energy/create.php
 */

declare(strict_types=1);

require_once __DIR__ . '/../../config/database.php';
require_once __DIR__ . '/../../services/EnergyDataService.php';
require_once __DIR__ . '/../../utils/response.php';
require_once __DIR__ . '/../../utils/validation.php';

if (($_SERVER['REQUEST_METHOD'] ?? 'GET') !== 'POST') {
    Response::error('Method Not Allowed. This endpoint accepts POST requests only.', [], 405);
}

try {
    $input = Validation::parseRequestInput();

    $service = new EnergyDataService();
    $record = $service->create($input);

    Response::success(
        $record->toArray(),
        sprintf('Energy record for %d-%02d created successfully.', $record->year, $record->month),
        201
    );

} catch (InvalidArgumentException $e) {
    Response::error($e->getMessage(), ['validation' => $e->getMessage()], 422);
} catch (Throwable $e) {
    error_log('[EnerVision API Error] ' . $e->getMessage());
    Response::error('Failed to create energy record.', ['error_type' => 'InternalServerError'], 500);
}
