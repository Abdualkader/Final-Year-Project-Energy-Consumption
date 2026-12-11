<?php
/**
 * EnerVision API — Energy Data Controller (Index / Query / Summary)
 *
 * GET /backend/api/energy/index.php
 *
 * Supported Query Parameters:
 * - summary: (bool) Return statistical summary instead of record list
 * - year: (int) Filter by specific calendar year (e.g., 2016)
 * - month: (int) Filter by calendar month (1–12)
 * - start_date & end_date: (YYYY-MM-DD) Filter by date range
 * - start_year & end_year: (int) Filter by year range
 * - building_id: (string) Target building identifier
 * - meter_id: (string) Target utility meter identifier
 * - sort: ('asc'|'desc') Sort ordering for records
 */

declare(strict_types=1);

require_once __DIR__ . '/../../config/database.php';
require_once __DIR__ . '/../../services/EnergyDataService.php';
require_once __DIR__ . '/../../utils/response.php';
require_once __DIR__ . '/../../utils/validation.php';

try {
    $service = new EnergyDataService();
    $params = Validation::parseRequestInput();

    $buildingId = !empty($params['building_id']) ? (string)$params['building_id'] : DEFAULT_BUILDING_ID;
    $meterId = !empty($params['meter_id']) ? (string)$params['meter_id'] : DEFAULT_METER_ID;
    $sort = !empty($params['sort']) && strtolower((string)$params['sort']) === 'desc' ? 'DESC' : 'ASC';

    // 1. Summary Query
    if (isset($params['summary']) && in_array(strtolower((string)$params['summary']), ['1', 'true', 'yes'], true)) {
        $yearFilter = isset($params['year']) ? (int)$params['year'] : null;
        $summary = $service->getSummaryMetrics($yearFilter, $buildingId);
        Response::success($summary, 'Energy consumption summary metrics retrieved successfully.');
    }

    // 2. Date Range Filter
    if (!empty($params['start_date']) && !empty($params['end_date'])) {
        $validator = new Validation();
        $validator->date('start_date', $params['start_date'])
                  ->date('end_date', $params['end_date']);

        if (!$validator->isValid()) {
            Response::error('Invalid date range parameters.', $validator->getFlattenedErrors(), 422);
        }

        $records = $service->getByDateRange((string)$params['start_date'], (string)$params['end_date'], $buildingId);
        Response::success($records, sprintf('Found %d records in the specified date range.', count($records)));
    }

    // 3. Year Range Filter
    if (!empty($params['start_year']) && !empty($params['end_year'])) {
        $validator = new Validation();
        $validator->year('start_year', $params['start_year'])
                  ->year('end_year', $params['end_year']);

        if (!$validator->isValid()) {
            Response::error('Invalid year range parameters.', $validator->getFlattenedErrors(), 422);
        }

        $records = $service->getByYearRange((int)$params['start_year'], (int)$params['end_year'], $buildingId);
        Response::success($records, sprintf('Found %d records in the specified year range.', count($records)));
    }

    // 4. Single Month Filter (optionally by year)
    if (!empty($params['month'])) {
        $validator = new Validation();
        $validator->month('month', $params['month']);
        if (!empty($params['year'])) {
            $validator->year('year', $params['year']);
        }

        if (!$validator->isValid()) {
            Response::error('Invalid month query parameters.', $validator->getFlattenedErrors(), 422);
        }

        $yearFilter = !empty($params['year']) ? (int)$params['year'] : null;
        $records = $service->getByMonth((int)$params['month'], $yearFilter, $buildingId);
        Response::success($records, sprintf('Found %d records for month %d.', count($records), (int)$params['month']));
    }

    // 5. Single Year Filter
    if (!empty($params['year'])) {
        $validator = new Validation();
        $validator->year('year', $params['year']);

        if (!$validator->isValid()) {
            Response::error('Invalid year parameter.', $validator->getFlattenedErrors(), 422);
        }

        $records = $service->getByYear((int)$params['year'], $buildingId);
        Response::success($records, sprintf('Found %d records for year %d.', count($records), (int)$params['year']));
    }

    // 6. Default: All Records
    $records = $service->getAll($buildingId, $meterId, $sort);
    Response::success($records, sprintf('Retrieved %d energy records successfully.', count($records)));

} catch (Throwable $e) {
    error_log('[EnerVision API Error] ' . $e->getMessage());
    Response::error('Failed to process energy data request.', ['error_type' => 'InternalServerError'], 500);
}
