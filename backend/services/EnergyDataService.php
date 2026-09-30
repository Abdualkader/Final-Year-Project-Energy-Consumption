<?php
/**
 * EnerVision — EnergyData Service
 *
 * Encapsulates business logic, prepared SQL queries, filtering,
 * statistical aggregation, and CRUD operations for energy consumption records.
 */

declare(strict_types=1);

require_once __DIR__ . '/../config/database.php';
require_once __DIR__ . '/../models/EnergyData.php';
require_once __DIR__ . '/../utils/validation.php';

class EnergyDataService
{
    private PDO $pdo;

    public function __construct(?PDO $pdo = null)
    {
        $this->pdo = $pdo ?? Database::getConnection();
    }

    /**
     * Retrieve all energy records with optional building/meter filtering and ordering.
     *
     * @return array<int, array<string, mixed>>
     */
    public function getAll(?string $buildingId = null, ?string $meterId = null, string $sortOrder = 'ASC'): array
    {
        $sortOrder = strtoupper($sortOrder) === 'DESC' ? 'DESC' : 'ASC';
        $sql = 'SELECT * FROM energy_data WHERE 1=1';
        $params = [];

        if ($buildingId !== null && trim($buildingId) !== '') {
            $sql .= ' AND building_id = :building_id';
            $params[':building_id'] = trim($buildingId);
        }

        if ($meterId !== null && trim($meterId) !== '') {
            $sql .= ' AND meter_id = :meter_id';
            $params[':meter_id'] = trim($meterId);
        }

        $sql .= " ORDER BY record_date {$sortOrder}, id {$sortOrder}";

        $stmt = $this->pdo->prepare($sql);
        $stmt->execute($params);

        return $stmt->fetchAll();
    }

    /**
     * Retrieve a single energy record by its ID.
     */
    public function getById(int $id): ?EnergyData
    {
        $stmt = $this->pdo->prepare('SELECT * FROM energy_data WHERE id = :id LIMIT 1');
        $stmt->execute([':id' => $id]);
        $row = $stmt->fetch();

        return $row ? EnergyData::fromArray($row) : null;
    }

    /**
     * Retrieve a specific monthly record for a building and meter.
     */
    public function getByBuildingMeterMonthYear(string $buildingId, string $meterId, int $year, int $month): ?EnergyData
    {
        $stmt = $this->pdo->prepare('
            SELECT * FROM energy_data
            WHERE building_id = :building_id
              AND meter_id = :meter_id
              AND year = :year
              AND month = :month
            LIMIT 1
        ');
        $stmt->execute([
            ':building_id' => trim($buildingId),
            ':meter_id'    => trim($meterId),
            ':year'        => $year,
            ':month'       => $month,
        ]);
        $row = $stmt->fetch();

        return $row ? EnergyData::fromArray($row) : null;
    }

    /**
     * Retrieve records for a specific calendar year.
     *
     * @return array<int, array<string, mixed>>
     */
    public function getByYear(int $year, ?string $buildingId = null): array
    {
        $sql = 'SELECT * FROM energy_data WHERE year = :year';
        $params = [':year' => $year];

        if ($buildingId !== null && trim($buildingId) !== '') {
            $sql .= ' AND building_id = :building_id';
            $params[':building_id'] = trim($buildingId);
        }

        $sql .= ' ORDER BY month ASC';
        $stmt = $this->pdo->prepare($sql);
        $stmt->execute($params);

        return $stmt->fetchAll();
    }

    /**
     * Retrieve records for a specific calendar month (1–12), optionally filtered by year.
     *
     * @return array<int, array<string, mixed>>
     */
    public function getByMonth(int $month, ?int $year = null, ?string $buildingId = null): array
    {
        $sql = 'SELECT * FROM energy_data WHERE month = :month';
        $params = [':month' => $month];

        if ($year !== null) {
            $sql .= ' AND year = :year';
            $params[':year'] = $year;
        }

        if ($buildingId !== null && trim($buildingId) !== '') {
            $sql .= ' AND building_id = :building_id';
            $params[':building_id'] = trim($buildingId);
        }

        $sql .= ' ORDER BY year ASC, month ASC';
        $stmt = $this->pdo->prepare($sql);
        $stmt->execute($params);

        return $stmt->fetchAll();
    }

    /**
     * Retrieve records within a date range (inclusive).
     *
     * @return array<int, array<string, mixed>>
     */
    public function getByDateRange(string $startDate, string $endDate, ?string $buildingId = null): array
    {
        $sql = 'SELECT * FROM energy_data WHERE record_date >= :start_date AND record_date <= :end_date';
        $params = [
            ':start_date' => $startDate,
            ':end_date'   => $endDate,
        ];

        if ($buildingId !== null && trim($buildingId) !== '') {
            $sql .= ' AND building_id = :building_id';
            $params[':building_id'] = trim($buildingId);
        }

        $sql .= ' ORDER BY record_date ASC';
        $stmt = $this->pdo->prepare($sql);
        $stmt->execute($params);

        return $stmt->fetchAll();
    }

    /**
     * Retrieve records within a year range (inclusive).
     *
     * @return array<int, array<string, mixed>>
     */
    public function getByYearRange(int $startYear, int $endYear, ?string $buildingId = null): array
    {
        $sql = 'SELECT * FROM energy_data WHERE year >= :start_year AND year <= :end_year';
        $params = [
            ':start_year' => $startYear,
            ':end_year'   => $endYear,
        ];

        if ($buildingId !== null && trim($buildingId) !== '') {
            $sql .= ' AND building_id = :building_id';
            $params[':building_id'] = trim($buildingId);
        }

        $sql .= ' ORDER BY year ASC, month ASC';
        $stmt = $this->pdo->prepare($sql);
        $stmt->execute($params);

        return $stmt->fetchAll();
    }

    /**
     * Calculate summary statistics for energy consumption.
     *
     * @return array<string, mixed>
     */
    public function getSummaryMetrics(?int $year = null, ?string $buildingId = null): array
    {
        $sql = '
            SELECT
                COUNT(*) AS total_records,
                COALESCE(ROUND(SUM(consumption_kwh), 2), 0.0) AS total_consumption_kwh,
                COALESCE(ROUND(AVG(consumption_kwh), 2), 0.0) AS avg_consumption_kwh,
                COALESCE(ROUND(MIN(consumption_kwh), 2), 0.0) AS min_consumption_kwh,
                COALESCE(ROUND(MAX(consumption_kwh), 2), 0.0) AS max_consumption_kwh,
                COALESCE(ROUND(MAX(peak_demand_kwh), 2), 0.0) AS highest_peak_demand_kw,
                MIN(record_date) AS earliest_date,
                MAX(record_date) AS latest_date
            FROM energy_data
            WHERE 1=1
        ';
        $params = [];

        if ($year !== null) {
            $sql .= ' AND year = :year';
            $params[':year'] = $year;
        }

        if ($buildingId !== null && trim($buildingId) !== '') {
            $sql .= ' AND building_id = :building_id';
            $params[':building_id'] = trim($buildingId);
        }

        $stmt = $this->pdo->prepare($sql);
        $stmt->execute($params);
        $result = $stmt->fetch();

        return [
            'total_records'          => (int)($result['total_records'] ?? 0),
            'total_consumption_kwh'  => (float)($result['total_consumption_kwh'] ?? 0.0),
            'avg_consumption_kwh'    => (float)($result['avg_consumption_kwh'] ?? 0.0),
            'min_consumption_kwh'    => (float)($result['min_consumption_kwh'] ?? 0.0),
            'max_consumption_kwh'    => (float)($result['max_consumption_kwh'] ?? 0.0),
            'highest_peak_demand_kw' => (float)($result['highest_peak_demand_kw'] ?? 0.0),
            'earliest_date'          => $result['earliest_date'] ?? null,
            'latest_date'            => $result['latest_date'] ?? null,
            'building_id'            => $buildingId ?: DEFAULT_BUILDING_ID,
            'year_filter'            => $year,
        ];
    }

    /**
     * Create a new monthly energy consumption record.
     *
     * @param array<string, mixed> $data
     * @throws InvalidArgumentException If validation fails or duplicate entry exists
     */
    public function create(array $data): EnergyData
    {
        $validator = new Validation();
        $validator->required('year', $data['year'] ?? null)
                  ->year('year', $data['year'] ?? null)
                  ->required('month', $data['month'] ?? null)
                  ->month('month', $data['month'] ?? null)
                  ->required('consumption_kwh', $data['consumption_kwh'] ?? null)
                  ->consumption('consumption_kwh', $data['consumption_kwh'] ?? null);

        if (isset($data['mean_hourly_kwh']) && $data['mean_hourly_kwh'] !== '') {
            $validator->numeric('mean_hourly_kwh', $data['mean_hourly_kwh'], 0.0);
        }
        if (isset($data['peak_demand_kwh']) && $data['peak_demand_kwh'] !== '') {
            $validator->numeric('peak_demand_kwh', $data['peak_demand_kwh'], 0.0);
        }
        if (isset($data['min_hourly_kwh']) && $data['min_hourly_kwh'] !== '') {
            $validator->numeric('min_hourly_kwh', $data['min_hourly_kwh'], 0.0);
        }
        if (isset($data['std_hourly_kwh']) && $data['std_hourly_kwh'] !== '') {
            $validator->numeric('std_hourly_kwh', $data['std_hourly_kwh'], 0.0);
        }
        if (isset($data['hours_count']) && $data['hours_count'] !== '') {
            $validator->numeric('hours_count', $data['hours_count'], 1, 744);
        }

        if (!$validator->isValid()) {
            throw new InvalidArgumentException(implode(' ', $validator->getFlattenedErrors()));
        }

        $buildingId = !empty($data['building_id']) ? trim((string)$data['building_id']) : DEFAULT_BUILDING_ID;
        $meterId = !empty($data['meter_id']) ? trim((string)$data['meter_id']) : DEFAULT_METER_ID;
        $year = (int)$data['year'];
        $month = (int)$data['month'];

        // Check for duplicate monthly record
        $existing = $this->getByBuildingMeterMonthYear($buildingId, $meterId, $year, $month);
        if ($existing !== null) {
            throw new InvalidArgumentException(
                "An energy record for building '{$buildingId}', meter '{$meterId}', year {$year}, and month {$month} already exists."
            );
        }

        $recordDate = !empty($data['record_date'])
            ? (string)$data['record_date']
            : sprintf('%04d-%02d-01', $year, $month);

        $consumptionKwh = (float)$data['consumption_kwh'];
        $daysInMonth = (int)date('t', strtotime(sprintf('%04d-%02d-01', $year, $month)));
        $hoursCount = isset($data['hours_count']) && $data['hours_count'] !== ''
            ? (int)$data['hours_count']
            : ($daysInMonth * 24);

        $timeIndex = isset($data['time_index']) && $data['time_index'] !== ''
            ? (int)$data['time_index']
            : max(1, ($year - 2016) * 12 + $month);

        $meanHourly = isset($data['mean_hourly_kwh']) && $data['mean_hourly_kwh'] !== ''
            ? (float)$data['mean_hourly_kwh']
            : round($consumptionKwh / max(1, $hoursCount), 3);

        $peakDemand = isset($data['peak_demand_kwh']) && $data['peak_demand_kwh'] !== '' ? (float)$data['peak_demand_kwh'] : null;
        $minHourly = isset($data['min_hourly_kwh']) && $data['min_hourly_kwh'] !== '' ? (float)$data['min_hourly_kwh'] : null;
        $stdHourly = isset($data['std_hourly_kwh']) && $data['std_hourly_kwh'] !== '' ? (float)$data['std_hourly_kwh'] : null;

        $stmt = $this->pdo->prepare('
            INSERT INTO energy_data (
                building_id, meter_id, record_date, month, year,
                consumption_kwh, mean_hourly_kwh, peak_demand_kwh, min_hourly_kwh,
                std_hourly_kwh, hours_count, time_index
            ) VALUES (
                :building_id, :meter_id, :record_date, :month, :year,
                :consumption_kwh, :mean_hourly_kwh, :peak_demand_kwh, :min_hourly_kwh,
                :std_hourly_kwh, :hours_count, :time_index
            )
        ');

        $stmt->execute([
            ':building_id'     => $buildingId,
            ':meter_id'        => $meterId,
            ':record_date'     => $recordDate,
            ':month'           => $month,
            ':year'            => $year,
            ':consumption_kwh' => $consumptionKwh,
            ':mean_hourly_kwh' => $meanHourly,
            ':peak_demand_kwh' => $peakDemand,
            ':min_hourly_kwh'  => $minHourly,
            ':std_hourly_kwh'  => $stdHourly,
            ':hours_count'     => $hoursCount,
            ':time_index'      => $timeIndex,
        ]);

        $newId = (int)$this->pdo->lastInsertId();
        $record = $this->getById($newId);

        if (!$record) {
            throw new RuntimeException('Failed to retrieve newly inserted energy data record.');
        }

        return $record;
    }

    /**
     * Update an existing energy consumption record.
     *
     * @param int $id Record ID
     * @param array<string, mixed> $data Update payload
     * @throws InvalidArgumentException If record does not exist or validation fails
     */
    public function update(int $id, array $data): EnergyData
    {
        $existing = $this->getById($id);
        if (!$existing) {
            throw new InvalidArgumentException("Energy record with ID {$id} not found.");
        }

        $validator = new Validation();
        if (isset($data['year'])) {
            $validator->year('year', $data['year']);
        }
        if (isset($data['month'])) {
            $validator->month('month', $data['month']);
        }
        if (isset($data['consumption_kwh'])) {
            $validator->consumption('consumption_kwh', $data['consumption_kwh']);
        }
        if (isset($data['mean_hourly_kwh']) && $data['mean_hourly_kwh'] !== '') {
            $validator->numeric('mean_hourly_kwh', $data['mean_hourly_kwh'], 0.0);
        }
        if (isset($data['peak_demand_kwh']) && $data['peak_demand_kwh'] !== '') {
            $validator->numeric('peak_demand_kwh', $data['peak_demand_kwh'], 0.0);
        }

        if (!$validator->isValid()) {
            throw new InvalidArgumentException(implode(' ', $validator->getFlattenedErrors()));
        }

        $targetYear = isset($data['year']) ? (int)$data['year'] : $existing->year;
        $targetMonth = isset($data['month']) ? (int)$data['month'] : $existing->month;
        $targetBuilding = isset($data['building_id']) ? trim((string)$data['building_id']) : $existing->building_id;
        $targetMeter = isset($data['meter_id']) ? trim((string)$data['meter_id']) : $existing->meter_id;

        // Check if updating year/month introduces a conflict with another record
        if ($targetYear !== $existing->year || $targetMonth !== $existing->month) {
            $conflict = $this->getByBuildingMeterMonthYear($targetBuilding, $targetMeter, $targetYear, $targetMonth);
            if ($conflict && $conflict->id !== $id) {
                throw new InvalidArgumentException(
                    "Cannot update record: An existing entry already exists for {$targetBuilding}, {$targetYear}-{$targetMonth}."
                );
            }
        }

        $recordDate = sprintf('%04d-%02d-01', $targetYear, $targetMonth);
        $consumptionKwh = isset($data['consumption_kwh']) ? (float)$data['consumption_kwh'] : $existing->consumption_kwh;
        $meanHourly = array_key_exists('mean_hourly_kwh', $data) ? ($data['mean_hourly_kwh'] !== null ? (float)$data['mean_hourly_kwh'] : null) : $existing->mean_hourly_kwh;
        $peakDemand = array_key_exists('peak_demand_kwh', $data) ? ($data['peak_demand_kwh'] !== null ? (float)$data['peak_demand_kwh'] : null) : $existing->peak_demand_kwh;
        $minHourly = array_key_exists('min_hourly_kwh', $data) ? ($data['min_hourly_kwh'] !== null ? (float)$data['min_hourly_kwh'] : null) : $existing->min_hourly_kwh;
        $stdHourly = array_key_exists('std_hourly_kwh', $data) ? ($data['std_hourly_kwh'] !== null ? (float)$data['std_hourly_kwh'] : null) : $existing->std_hourly_kwh;
        $hoursCount = array_key_exists('hours_count', $data) ? ($data['hours_count'] !== null ? (int)$data['hours_count'] : null) : $existing->hours_count;
        $timeIndex = array_key_exists('time_index', $data) ? ($data['time_index'] !== null ? (int)$data['time_index'] : null) : $existing->time_index;

        $stmt = $this->pdo->prepare('
            UPDATE energy_data SET
                building_id = :building_id,
                meter_id = :meter_id,
                record_date = :record_date,
                month = :month,
                year = :year,
                consumption_kwh = :consumption_kwh,
                mean_hourly_kwh = :mean_hourly_kwh,
                peak_demand_kwh = :peak_demand_kwh,
                min_hourly_kwh = :min_hourly_kwh,
                std_hourly_kwh = :std_hourly_kwh,
                hours_count = :hours_count,
                time_index = :time_index
            WHERE id = :id
        ');

        $stmt->execute([
            ':id'              => $id,
            ':building_id'     => $targetBuilding,
            ':meter_id'        => $targetMeter,
            ':record_date'     => $recordDate,
            ':month'           => $targetMonth,
            ':year'            => $targetYear,
            ':consumption_kwh' => $consumptionKwh,
            ':mean_hourly_kwh' => $meanHourly,
            ':peak_demand_kwh' => $peakDemand,
            ':min_hourly_kwh'  => $minHourly,
            ':std_hourly_kwh'  => $stdHourly,
            ':hours_count'     => $hoursCount,
            ':time_index'      => $timeIndex,
        ]);

        $updated = $this->getById($id);
        if (!$updated) {
            throw new RuntimeException('Failed to retrieve updated energy data record.');
        }

        return $updated;
    }

    /**
     * Delete an energy record by ID.
     *
     * @throws InvalidArgumentException If record does not exist
     */
    public function delete(int $id): bool
    {
        $existing = $this->getById($id);
        if (!$existing) {
            throw new InvalidArgumentException("Energy record with ID {$id} not found.");
        }

        $stmt = $this->pdo->prepare('DELETE FROM energy_data WHERE id = :id');
        $stmt->execute([':id' => $id]);

        return $stmt->rowCount() > 0;
    }
}
