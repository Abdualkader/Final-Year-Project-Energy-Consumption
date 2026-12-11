<?php
/**
 * EnerVision — Report Service
 *
 * Implements business logic for generating, persisting, and exporting
 * energy consumption summaries, seasonal comparisons, and audit reports.
 */

declare(strict_types=1);

require_once __DIR__ . '/../config/database.php';
require_once __DIR__ . '/../models/Report.php';
require_once __DIR__ . '/../utils/validation.php';

class ReportService
{
    private PDO $pdo;

    public function __construct(?PDO $pdo = null)
    {
        $this->pdo = $pdo ?? Database::getConnection();
    }

    /**
     * Generate a monthly energy consumption summary report across a specified date range.
     *
     * @return array<string, mixed>
     */
    public function generateMonthlySummary(
        string $startDate,
        string $endDate,
        string $buildingId = DEFAULT_BUILDING_ID,
        float $tariffPerKwh = 0.12
    ): array {
        $stmt = $this->pdo->prepare('
            SELECT *
            FROM energy_data
            WHERE building_id = :building_id
              AND record_date >= :start_date
              AND record_date <= :end_date
            ORDER BY record_date ASC
        ');
        $stmt->execute([
            ':building_id' => $buildingId,
            ':start_date'  => $startDate,
            ':end_date'    => $endDate,
        ]);
        $records = $stmt->fetchAll();

        if (empty($records)) {
            return [
                'building_id'           => $buildingId,
                'start_date'            => $startDate,
                'end_date'              => $endDate,
                'record_count'          => 0,
                'total_consumption_kwh' => 0.0,
                'average_monthly_kwh'   => 0.0,
                'estimated_cost_usd'    => 0.0,
                'max_month'             => null,
                'min_month'             => null,
                'peak_demand_kw'        => 0.0,
                'records'               => [],
            ];
        }

        $totalKwh = 0.0;
        $peakKw = 0.0;
        $maxRecord = null;
        $minRecord = null;
        $formattedRecords = [];

        foreach ($records as $r) {
            $kwh = (float)$r['consumption_kwh'];
            $totalKwh += $kwh;

            $demand = isset($r['peak_demand_kwh']) ? (float)$r['peak_demand_kwh'] : 0.0;
            if ($demand > $peakKw) {
                $peakKw = $demand;
            }

            if ($maxRecord === null || $kwh > (float)$maxRecord['consumption_kwh']) {
                $maxRecord = $r;
            }
            if ($minRecord === null || $kwh < (float)$minRecord['consumption_kwh']) {
                $minRecord = $r;
            }

            $formattedRecords[] = [
                'id'              => (int)$r['id'],
                'record_date'     => $r['record_date'],
                'year'            => (int)$r['year'],
                'month'           => (int)$r['month'],
                'consumption_kwh' => $kwh,
                'mean_hourly_kwh' => isset($r['mean_hourly_kwh']) ? (float)$r['mean_hourly_kwh'] : null,
                'peak_demand_kwh' => isset($r['peak_demand_kwh']) ? (float)$r['peak_demand_kwh'] : null,
                'min_hourly_kwh'  => isset($r['min_hourly_kwh']) ? (float)$r['min_hourly_kwh'] : null,
                'estimated_cost'  => round($kwh * $tariffPerKwh, 2),
            ];
        }

        $recordCount = count($records);
        $avgKwh = $recordCount > 0 ? round($totalKwh / $recordCount, 3) : 0.0;

        return [
            'report_type'           => 'monthly_summary',
            'building_id'           => $buildingId,
            'start_date'            => $startDate,
            'end_date'              => $endDate,
            'record_count'          => $recordCount,
            'total_consumption_kwh' => round($totalKwh, 3),
            'average_monthly_kwh'   => $avgKwh,
            'tariff_rate'           => $tariffPerKwh,
            'estimated_cost_usd'    => round($totalKwh * $tariffPerKwh, 2),
            'peak_demand_kw'        => round($peakKw, 3),
            'max_month'             => $maxRecord ? [
                'month'           => (int)$maxRecord['month'],
                'year'            => (int)$maxRecord['year'],
                'consumption_kwh' => (float)$maxRecord['consumption_kwh'],
            ] : null,
            'min_month'             => $minRecord ? [
                'month'           => (int)$minRecord['month'],
                'year'            => (int)$minRecord['year'],
                'consumption_kwh' => (float)$minRecord['consumption_kwh'],
            ] : null,
            'records'               => $formattedRecords,
        ];
    }

    /**
     * Generate an analytical comparison report between predictions and historical actuals.
     *
     * @return array<string, mixed>
     */
    public function generatePredictionComparison(
        int $predictionYear = 2018,
        string $buildingId = DEFAULT_BUILDING_ID
    ): array {
        // 1. Fetch predictions for target year
        $predStmt = $this->pdo->prepare('
            SELECT *
            FROM predictions
            WHERE building_id = :building_id
              AND prediction_year = :year
            ORDER BY prediction_month ASC
        ');
        $predStmt->execute([
            ':building_id' => $buildingId,
            ':year'        => $predictionYear,
        ]);
        $predictions = $predStmt->fetchAll();

        // 2. Fetch preceding year historical baseline (e.g., 2017 baseline for 2018 predictions)
        $baselineYear = $predictionYear - 1;
        $baseStmt = $this->pdo->prepare('
            SELECT month, consumption_kwh, peak_demand_kwh
            FROM energy_data
            WHERE building_id = :building_id
              AND year = :year
            ORDER BY month ASC
        ');
        $baseStmt->execute([
            ':building_id' => $buildingId,
            ':year'        => $baselineYear,
        ]);
        $baselineRows = $baseStmt->fetchAll();

        $baselineByMonth = [];
        foreach ($baselineRows as $b) {
            $baselineByMonth[(int)$b['month']] = (float)$b['consumption_kwh'];
        }

        $comparisonRecords = [];
        $totalPredicted = 0.0;
        $totalBaseline = 0.0;
        $modelName = 'Harmonic Seasonal Linear Regression';
        $modelVersion = '2.0.0';

        foreach ($predictions as $p) {
            $m = (int)$p['prediction_month'];
            $predKwh = (float)$p['predicted_consumption_kwh'];
            $baseKwh = $baselineByMonth[$m] ?? null;

            $totalPredicted += $predKwh;
            if ($baseKwh !== null) {
                $totalBaseline += $baseKwh;
                $diff = $predKwh - $baseKwh;
                $diffPct = $baseKwh > 0 ? round(($diff / $baseKwh) * 100, 2) : 0.0;
            } else {
                $diff = null;
                $diffPct = null;
            }

            if (!empty($p['model_name'])) {
                $modelName = $p['model_name'];
            }
            if (!empty($p['model_version'])) {
                $modelVersion = $p['model_version'];
            }

            $comparisonRecords[] = [
                'month'                     => $m,
                'prediction_date'           => $p['prediction_date'],
                'predicted_consumption_kwh' => round($predKwh, 3),
                'baseline_year'             => $baselineYear,
                'baseline_consumption_kwh'  => $baseKwh !== null ? round($baseKwh, 3) : null,
                'difference_kwh'            => $diff !== null ? round($diff, 3) : null,
                'difference_pct'            => $diffPct,
            ];
        }

        $overallDiff = $totalBaseline > 0 ? round($totalPredicted - $totalBaseline, 3) : 0.0;
        $overallDiffPct = $totalBaseline > 0 ? round(($overallDiff / $totalBaseline) * 100, 2) : 0.0;

        return [
            'report_type'           => 'prediction_comparison',
            'building_id'           => $buildingId,
            'prediction_year'       => $predictionYear,
            'baseline_year'         => $baselineYear,
            'model_name'            => $modelName,
            'model_version'         => $modelVersion,
            'total_predicted_kwh'   => round($totalPredicted, 3),
            'total_baseline_kwh'    => round($totalBaseline, 3),
            'net_difference_kwh'    => $overallDiff,
            'net_difference_pct'    => $overallDiffPct,
            'month_count'           => count($comparisonRecords),
            'comparison'            => $comparisonRecords,
        ];
    }

    /**
     * Persist an analytical report snapshot to the database.
     *
     * @param array<string, mixed> $data
     */
    public function saveReport(array $data, ?int $userId = null): array
    {
        $buildingId = !empty($data['building_id']) ? (string)$data['building_id'] : DEFAULT_BUILDING_ID;
        $title = !empty($data['report_title']) ? (string)$data['report_title'] : 'Energy Analytics Report';
        $type = !empty($data['report_type']) ? (string)$data['report_type'] : 'monthly_summary';
        $startDate = !empty($data['start_date']) ? (string)$data['start_date'] : date('Y-01-01');
        $endDate = !empty($data['end_date']) ? (string)$data['end_date'] : date('Y-12-31');
        $summaryText = isset($data['summary_text']) ? (string)$data['summary_text'] : null;

        $stmt = $this->pdo->prepare('
            INSERT INTO reports (
                building_id,
                report_title,
                report_type,
                start_date,
                end_date,
                summary_text,
                created_by
            ) VALUES (
                :building_id,
                :report_title,
                :report_type,
                :start_date,
                :end_date,
                :summary_text,
                :created_by
            )
        ');
        $stmt->execute([
            ':building_id'   => $buildingId,
            ':report_title'  => $title,
            ':report_type'   => $type,
            ':start_date'    => $startDate,
            ':end_date'      => $endDate,
            ':summary_text'  => $summaryText,
            ':created_by'    => $userId,
        ]);

        $id = (int)$this->pdo->lastInsertId();

        return [
            'id'           => $id,
            'building_id'  => $buildingId,
            'report_title' => $title,
            'report_type'  => $type,
            'start_date'   => $startDate,
            'end_date'     => $endDate,
            'summary_text' => $summaryText,
            'created_by'   => $userId,
            'created_at'   => date('Y-m-d H:i:s'),
        ];
    }

    /**
     * Retrieve all saved reports with user metadata.
     *
     * @return array<int, array<string, mixed>>
     */
    public function getAllReports(string $buildingId = DEFAULT_BUILDING_ID, int $limit = 50): array
    {
        $stmt = $this->pdo->prepare('
            SELECT r.*, u.name AS author_name, u.email AS author_email
            FROM reports r
            LEFT JOIN users u ON r.created_by = u.id
            WHERE r.building_id = :building_id
            ORDER BY r.created_at DESC
            LIMIT :limit
        ');
        $stmt->bindValue(':building_id', $buildingId, PDO::PARAM_STR);
        $stmt->bindValue(':limit', $limit, PDO::PARAM_INT);
        $stmt->execute();

        return $stmt->fetchAll();
    }

    /**
     * Retrieve a single saved report by ID.
     */
    public function getReportById(int $id): ?array
    {
        $stmt = $this->pdo->prepare('
            SELECT r.*, u.name AS author_name, u.email AS author_email
            FROM reports r
            LEFT JOIN users u ON r.created_by = u.id
            WHERE r.id = :id
            LIMIT 1
        ');
        $stmt->execute([':id' => $id]);
        $row = $stmt->fetch();

        return $row ?: null;
    }

    /**
     * Delete a saved report record by ID.
     */
    public function deleteReport(int $id): bool
    {
        $stmt = $this->pdo->prepare('DELETE FROM reports WHERE id = :id');
        $stmt->execute([':id' => $id]);

        return $stmt->rowCount() > 0;
    }
}

