<?php
/**
 * EnerVision API — Predictions Controller
 *
 * GET / POST /backend/api/predictions/index.php
 */

declare(strict_types=1);

require_once __DIR__ . '/../../config/database.php';
require_once __DIR__ . '/../../services/PredictionService.php';
require_once __DIR__ . '/../../utils/response.php';
require_once __DIR__ . '/../../utils/validation.php';

$method = $_SERVER['REQUEST_METHOD'] ?? 'GET';

try {
    $service = new PredictionService();
    $params = Validation::parseRequestInput();

    // GET: List predictions
    if ($method === 'GET') {
        $buildingId = !empty($params['building_id']) ? (string)$params['building_id'] : DEFAULT_BUILDING_ID;
        if (!empty($params['year'])) {
            $records = $service->getByYear((int)$params['year']);
        } else {
            $records = $service->getAll($buildingId);
        }
        Response::success($records, sprintf('Retrieved %d prediction records.', count($records)));
    }

    // POST: Store new prediction record
    if ($method === 'POST') {
        $prediction = $service->savePrediction($params);
        Response::success(
            $prediction->toArray(),
            sprintf('Prediction for %d-%02d saved successfully.', $prediction->prediction_year, $prediction->prediction_month),
            201
        );
    }

    Response::error('Method Not Allowed.', [], 405);

} catch (InvalidArgumentException $e) {
    Response::error($e->getMessage(), ['validation' => $e->getMessage()], 422);
} catch (Throwable $e) {
    error_log('[EnerVision API Error] ' . $e->getMessage());
    Response::error('Failed to process prediction request.', ['exception' => $e->getMessage()], 500);
}
