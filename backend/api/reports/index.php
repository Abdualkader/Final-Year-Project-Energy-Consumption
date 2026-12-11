<?php
/**
 * EnerVision API — Reports Controller
 *
 * RESTful endpoint for managing analytical energy reports:
 * - GET    /backend/api/reports/index.php               (List all saved reports)
 * - GET    /backend/api/reports/index.php?id={id}       (Retrieve single report)
 * - GET    /backend/api/reports/index.php?generate=1    (Generate report on the fly)
 * - POST   /backend/api/reports/index.php              (Generate report or save snapshot)
 * - DELETE /backend/api/reports/index.php?id={id}       (Delete report)
 */

declare(strict_types=1);

require_once __DIR__ . '/../../config/database.php';
require_once __DIR__ . '/../../services/ReportService.php';
require_once __DIR__ . '/../../utils/response.php';
require_once __DIR__ . '/../../utils/validation.php';

$method = $_SERVER['REQUEST_METHOD'] ?? 'GET';

try {
    $service = new ReportService();
    $params = Validation::parseRequestInput();

    // Determine current user ID if logged in
    session_start();
    $userId = $_SESSION['user_id'] ?? null;
    session_write_close();

    // =========================================================================
    // GET: Retrieve Saved Reports or Generate on the Fly
    // =========================================================================
    if ($method === 'GET') {
        // 1. Single Report by ID
        if (!empty($params['id'])) {
            $id = (int)$params['id'];
            $report = $service->getReportById($id);
            if (!$report) {
                Response::error(sprintf('Report with ID %d not found.', $id), [], 404);
            }
            Response::success($report, 'Report retrieved successfully.');
        }

        // 2. Generate on the fly via GET
        if (isset($params['generate'])) {
            $type = $params['type'] ?? 'monthly_summary';
            $buildingId = !empty($params['building_id']) ? (string)$params['building_id'] : DEFAULT_BUILDING_ID;

            if ($type === 'prediction_comparison') {
                $year = isset($params['year']) ? (int)$params['year'] : 2018;
                $data = $service->generatePredictionComparison($year, $buildingId);
                Response::success($data, 'Prediction comparison report generated successfully.');
            } else {
                $startDate = !empty($params['start_date']) ? (string)$params['start_date'] : '2016-01-01';
                $endDate = !empty($params['end_date']) ? (string)$params['end_date'] : '2017-12-01';
                $tariff = isset($params['tariff']) ? (float)$params['tariff'] : 0.12;
                $data = $service->generateMonthlySummary($startDate, $endDate, $buildingId, $tariff);
                Response::success($data, 'Monthly summary report generated successfully.');
            }
        }

        // 3. List all saved reports
        $buildingId = !empty($params['building_id']) ? (string)$params['building_id'] : DEFAULT_BUILDING_ID;
        $limit = isset($params['limit']) ? (int)$params['limit'] : 50;
        $reports = $service->getAllReports($buildingId, $limit);

        Response::success(
            $reports,
            sprintf('Retrieved %d saved reports.', count($reports))
        );
    }

    // =========================================================================
    // POST: Generate Preview or Save Report
    // =========================================================================
    if ($method === 'POST') {
        $action = $params['action'] ?? 'generate';
        $buildingId = !empty($params['building_id']) ? (string)$params['building_id'] : DEFAULT_BUILDING_ID;

        if ($action === 'generate') {
            $type = $params['type'] ?? 'monthly_summary';

            if ($type === 'prediction_comparison') {
                $year = isset($params['year']) ? (int)$params['year'] : 2018;
                $data = $service->generatePredictionComparison($year, $buildingId);
                Response::success($data, 'Prediction comparison generated successfully.');
            } else {
                $startDate = !empty($params['start_date']) ? (string)$params['start_date'] : '2016-01-01';
                $endDate = !empty($params['end_date']) ? (string)$params['end_date'] : '2017-12-01';
                $tariff = isset($params['tariff']) ? (float)$params['tariff'] : 0.12;
                $data = $service->generateMonthlySummary($startDate, $endDate, $buildingId, $tariff);
                Response::success($data, 'Monthly summary report generated successfully.');
            }
        }

        if ($action === 'save') {
            $validator = new Validation();
            $validator->required('report_title', $params['report_title'] ?? null)
                      ->required('report_type', $params['report_type'] ?? null);

            if (!$validator->isValid()) {
                Response::error('Invalid report parameters.', $validator->getFlattenedErrors(), 422);
            }

            $saved = $service->saveReport($params, $userId);
            Response::success($saved, 'Report saved successfully.', 201);
        }

        Response::error('Unknown action parameter.', [], 400);
    }

    // =========================================================================
    // DELETE: Remove Saved Report
    // =========================================================================
    if ($method === 'DELETE') {
        if (empty($params['id'])) {
            Response::error('Report ID is required for deletion.', [], 422);
        }

        $id = (int)$params['id'];
        $deleted = $service->deleteReport($id);

        if (!$deleted) {
            Response::error(sprintf('Report with ID %d could not be found or deleted.', $id), [], 404);
        }

        Response::success(['id' => $id], 'Report deleted successfully.');
    }

    Response::error('Method Not Allowed.', [], 405);

} catch (Throwable $e) {
    error_log('[EnerVision Reports API Error] ' . $e->getMessage());
    Response::error('Failed to process report request.', ['error_type' => 'InternalServerError'], 500);
}

