<?php
/**
 * EnerVision API — Predictions Controller
 *
 * RESTful endpoint for managing predictions and triggering ML forecasts:
 * - GET  /backend/api/predictions/index.php              (List all / paginated history)
 * - GET  /backend/api/predictions/index.php?id={id}     (Retrieve prediction details with historical comparison)
 * - GET  /backend/api/predictions/index.php?year={year} (Filter predictions by year)
 * - POST /backend/api/predictions/index.php             (Generate ML prediction or manual save)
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

    // =========================================================================
    // GET: Retrieve Prediction Records
    // =========================================================================
    if ($method === 'GET') {
        // 1. Single Record Details by ID
        if (!empty($params['id'])) {
            $id = (int)$params['id'];
            $details = $service->getPredictionDetails($id);
            if (!$details) {
                Response::error(sprintf('Prediction record with ID %d not found.', $id), [], 404);
            }
            Response::success($details, 'Prediction details retrieved successfully.');
        }

        $buildingId = !empty($params['building_id']) ? (string)$params['building_id'] : DEFAULT_BUILDING_ID;

        // 2. Filter by Year
        if (!empty($params['year'])) {
            $year = (int)$params['year'];
            $records = $service->getByYear($year);
            Response::success(
                $records,
                sprintf('Retrieved %d prediction records for year %d.', count($records), $year)
            );
        }

        // 3. Paginated History
        if (isset($params['history']) || isset($params['limit']) || isset($params['offset'])) {
            $limit = isset($params['limit']) ? (int)$params['limit'] : 50;
            $offset = isset($params['offset']) ? (int)$params['offset'] : 0;
            $history = $service->getHistory($buildingId, $limit, $offset);
            Response::success(
                $history,
                sprintf('Retrieved %d prediction history records.', count($history['records']))
            );
        }

        // 4. Default: All Records
        $records = $service->getAll($buildingId);
        Response::success(
            $records,
            sprintf('Retrieved %d prediction records.', count($records))
        );
    }

    // =========================================================================
    // POST: Generate ML Prediction or Save Record
    // =========================================================================
    if ($method === 'POST') {
        $action = $params['action'] ?? null;
        $isGenerate = ($action === 'generate')
            || !empty($params['generate'])
            || (isset($params['year'], $params['month']) && !isset($params['predicted_consumption_kwh']));

        if ($isGenerate) {
            // Strict server-side input validation before type coercion
            $validator = new Validation();
            $validator->required('year', $params['year'] ?? null)
                      ->year('year', $params['year'] ?? null)
                      ->required('month', $params['month'] ?? null)
                      ->month('month', $params['month'] ?? null);

            if (isset($params['periods'])) {
                if (!filter_var($params['periods'], FILTER_VALIDATE_INT) || (int)$params['periods'] < 1 || (int)$params['periods'] > 12) {
                    $validator->addError('periods', 'Forecast horizon periods must be an integer between 1 and 12.');
                }
            }

            if (!$validator->isValid()) {
                Response::error(
                    'Invalid prediction generation parameters.',
                    $validator->getFlattenedErrors(),
                    422
                );
            }

            // Validated ML Inference Request
            $year = (int)$params['year'];
            $month = (int)$params['month'];
            $periods = isset($params['periods']) ? (int)$params['periods'] : 1;
            $buildingId = !empty($params['building_id']) ? (string)$params['building_id'] : null;
            $meterId = !empty($params['meter_id']) ? (string)$params['meter_id'] : null;
            $notes = !empty($params['notes']) ? (string)$params['notes'] : null;

            $result = $service->generateAndSavePrediction($year, $month, $periods, $buildingId, $meterId, $notes);
            Response::success(
                $result,
                sprintf('Successfully generated and persisted %d prediction record(s).', $result['generated_count']),
                201
            );
        }

        // Manual Prediction Save (idempotent upsert)
        $prediction = $service->saveOrUpdatePrediction($params);
        Response::success(
            $prediction->toArray(),
            sprintf('Prediction for %d-%02d saved successfully.', $prediction->prediction_year, $prediction->prediction_month),
            201
        );
    }

    Response::error('Method Not Allowed.', [], 405);

} catch (InvalidArgumentException $e) {
    Response::error($e->getMessage(), ['validation' => $e->getMessage()], 422);
} catch (PredictionExecutionException $e) {
    error_log(sprintf('[EnerVision Prediction API Error] [%s] %s', $e->getErrorCode(), $e->getMessage()));
    Response::error(
        $e->getMessage(),
        [
            'error_code' => $e->getErrorCode(),
            'details'    => $e->getDetails()
        ],
        500
    );
} catch (Throwable $e) {
    error_log('[EnerVision API Error] ' . $e->getMessage());
    Response::error('Failed to process prediction request.', ['error_type' => 'InternalServerError'], 500);
}
