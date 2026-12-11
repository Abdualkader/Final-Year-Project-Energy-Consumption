<?php
/**
 * EnerVision API — Update Energy Record
 *
 * POST / PUT /backend/api/energy/update.php
 */

declare(strict_types=1);

require_once __DIR__ . '/../../config/database.php';
require_once __DIR__ . '/../../services/EnergyDataService.php';
require_once __DIR__ . '/../../utils/response.php';
require_once __DIR__ . '/../../utils/validation.php';

$method = $_SERVER['REQUEST_METHOD'] ?? 'GET';
if (!in_array($method, ['POST', 'PUT', 'PATCH'], true)) {
    Response::error('Method Not Allowed. Use POST, PUT, or PATCH.', [], 405);
}

try {
    $input = Validation::parseRequestInput();

    $validator = new Validation();
    $validator->required('id', $input['id'] ?? null)
              ->id('id', $input['id'] ?? null);

    if (!$validator->isValid()) {
        Response::error('Missing or invalid record ID.', $validator->getFlattenedErrors(), 422);
    }

    $id = (int)$input['id'];
    $service = new EnergyDataService();
    $updated = $service->update($id, $input);

    Response::success(
        $updated->toArray(),
        sprintf('Energy record with ID %d updated successfully.', $id),
        200
    );

} catch (InvalidArgumentException $e) {
    $status = str_contains($e->getMessage(), 'not found') ? 404 : 422;
    Response::error($e->getMessage(), ['validation' => $e->getMessage()], $status);
} catch (Throwable $e) {
    error_log('[EnerVision API Error] ' . $e->getMessage());
    Response::error('Failed to update energy record.', ['error_type' => 'InternalServerError'], 500);
}
