<?php
/**
 * EnerVision API — Get Single Energy Record
 *
 * GET /backend/api/energy/get.php?id={id}
 */

declare(strict_types=1);

require_once __DIR__ . '/../../config/database.php';
require_once __DIR__ . '/../../services/EnergyDataService.php';
require_once __DIR__ . '/../../utils/response.php';
require_once __DIR__ . '/../../utils/validation.php';

try {
    $params = Validation::parseRequestInput();

    $validator = new Validation();
    $validator->required('id', $params['id'] ?? null)
              ->id('id', $params['id'] ?? null);

    if (!$validator->isValid()) {
        Response::error('Invalid ID parameter.', $validator->getFlattenedErrors(), 422);
    }

    $id = (int)$params['id'];
    $service = new EnergyDataService();
    $record = $service->getById($id);

    if (!$record) {
        Response::error(sprintf('Energy record with ID %d not found.', $id), ['id' => 'Record not found.'], 404);
    }

    Response::success($record->toArray(), 'Energy record retrieved successfully.');

} catch (Throwable $e) {
    error_log('[EnerVision API Error] ' . $e->getMessage());
    Response::error('Failed to retrieve energy record.', ['error_type' => 'InternalServerError'], 500);
}
