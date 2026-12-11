<?php
/**
 * EnerVision API — Historical Energy Dashboard Analytics Controller
 *
 * GET /backend/api/dashboard/index.php
 *
 * Query Parameters:
 * - year: (optional int) Filter analytics by calendar year (e.g. 2016, 2017)
 * - start_date: (optional YYYY-MM-DD) Filter analytics by range start
 * - end_date: (optional YYYY-MM-DD) Filter analytics by range end
 * - building_id: (optional string) Commercial building ID (default: Hog_office_Betsy)
 * - meter_id: (optional string) Meter ID (default: electricity)
 *
 * Response Structure:
 * - summary: Total kWh, Monthly Average, Min/Max consumption with month labels,
 *            Peak Demand kW, Earliest/Latest date, YoY % change
 * - timeline: Chronological monthly series for line charts
 * - monthly_comparison: Multi-year monthly matrix for comparison bar/column charts
 * - available_years: Array of distinct years available in database
 * - records: Full filtered monthly records list
 */

declare(strict_types=1);

require_once __DIR__ . '/../../config/database.php';
require_once __DIR__ . '/../../services/EnergyDataService.php';
require_once __DIR__ . '/../../utils/response.php';
require_once __DIR__ . '/../../utils/validation.php';

try {
    $service = new EnergyDataService();
    $params = Validation::parseRequestInput();

    $filters = [];
    $validator = new Validation();

    // 1. Building and Meter (Academic scope defaults)
    $filters['building_id'] = !empty($params['building_id']) ? (string)$params['building_id'] : DEFAULT_BUILDING_ID;
    $filters['meter_id'] = !empty($params['meter_id']) ? (string)$params['meter_id'] : DEFAULT_METER_ID;

    // 2. Year Filter
    if (isset($params['year']) && $params['year'] !== '') {
        $validator->year('year', $params['year']);
        if ($validator->isValid()) {
            $filters['year'] = (int)$params['year'];
        }
    }

    // 3. Date Range Filter
    $hasStart = !empty($params['start_date']);
    $hasEnd = !empty($params['end_date']);

    if ($hasStart || $hasEnd) {
        if (!$hasStart || !$hasEnd) {
            $validator->addError('date_range', 'Both start_date and end_date are required for range filtering.');
        } else {
            $validator->date('start_date', $params['start_date'])
                      ->date('end_date', $params['end_date']);

            if ($validator->isValid()) {
                if (strtotime((string)$params['start_date']) > strtotime((string)$params['end_date'])) {
                    $validator->addError('date_range', 'start_date cannot be later than end_date.');
                } else {
                    $filters['start_date'] = (string)$params['start_date'];
                    $filters['end_date'] = (string)$params['end_date'];
                }
            }
        }
    }

    if (!$validator->isValid()) {
        Response::error('Invalid dashboard filter parameters.', $validator->getFlattenedErrors(), 422);
    }

    // 4. Retrieve Analytics
    $analytics = $service->getDashboardAnalytics($filters);

    Response::success(
        $analytics,
        sprintf('Dashboard analytics retrieved successfully (%d records).', $analytics['summary']['total_records'])
    );

} catch (Throwable $e) {
    error_log('[EnerVision Dashboard API Error] ' . $e->getMessage());
    Response::error('Failed to retrieve dashboard analytics.', ['error_type' => 'InternalServerError'], 500);
}
