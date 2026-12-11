<?php
/**
 * EnerVision API — Delete Energy Record
 *
 * POST / DELETE /backend/api/energy/delete.php
 */

declare(strict_types=1);

require_once __DIR__ . '/../../config/database.php';
require_once __DIR__ . '/../../services/EnergyDataService.php';
require_once __DIR__ . '/../../utils/response.php';
require_once __DIR__ . '/../../utils/validation.php';

$method = $_SERVER['REQUEST_METHOD'] ?? 'GET';
if (!in_array($method, ['POST', 'DELETE'], true)) {
    Response::error('Method Not Allowed. Use POST or DELETE.', [], 405);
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
    $service->delete($id);

    Response::success(
        ['deleted_id' => $id],
        sprintf('Energy record with ID %d deleted successfully.', $id),
        200
    );

} catch (InvalidArgumentException $e) {
    Response::error($e->getMessage(), ['id' => $e->getMessage()], 404);
} catch (Throwable $e) {
    error_log('[EnerVision API Error] ' . $e->getMessage());
    Response::error('Failed to delete energy record.', ['error_type' => 'InternalServerError'], 500);
}
