<?php
/**
 * EnerVision — Prediction Service
 *
 * Encapsulates read/write operations for the predictions table,
 * providing the backend foundation for machine-learning model integration,
 * automated inference invocation via PythonPredictionBridge, and history queries.
 */

declare(strict_types=1);

require_once __DIR__ . '/../config/database.php';
require_once __DIR__ . '/../models/Prediction.php';
require_once __DIR__ . '/../utils/validation.php';
require_once __DIR__ . '/PythonPredictionBridge.php';

class PredictionService
{
    private PDO $pdo;
    private ?PythonPredictionBridge $pythonBridge;

    public function __construct(?PDO $pdo = null, ?PythonPredictionBridge $pythonBridge = null)
    {
        $this->pdo = $pdo ?? Database::getConnection();
        $this->pythonBridge = $pythonBridge;
    }

    /**
     * Retrieve all prediction records.
     *
     * @return array<int, array<string, mixed>>
     */
    public function getAll(?string $buildingId = null): array
    {
        $sql = 'SELECT * FROM predictions WHERE 1=1';
        $params = [];

        if ($buildingId !== null && trim($buildingId) !== '') {
            $sql .= ' AND building_id = :building_id';
            $params[':building_id'] = trim($buildingId);
        }

        $sql .= ' ORDER BY prediction_date ASC, id ASC';
        $stmt = $this->pdo->prepare($sql);
        $stmt->execute($params);

        return $stmt->fetchAll();
    }

    /**
     * Retrieve prediction history with pagination and total count metadata.
     *
     * @return array{total_records: int, limit: int, offset: int, records: array<int, array<string, mixed>>}
     */
    public function getHistory(?string $buildingId = null, int $limit = 50, int $offset = 0): array
    {
        $limit = max(1, min(500, $limit));
        $offset = max(0, $offset);

        $whereClause = ' WHERE 1=1';
        $params = [];

        if ($buildingId !== null && trim($buildingId) !== '') {
            $whereClause .= ' AND building_id = :building_id';
            $params[':building_id'] = trim($buildingId);
        }

        // Count total matching records
        $countStmt = $this->pdo->prepare('SELECT COUNT(*) FROM predictions' . $whereClause);
        $countStmt->execute($params);
        $totalRecords = (int)$countStmt->fetchColumn();

        // Retrieve paginated records (most recent forecast dates first)
        $sql = 'SELECT * FROM predictions' . $whereClause . ' ORDER BY prediction_date DESC, id DESC LIMIT :limit OFFSET :offset';
        $stmt = $this->pdo->prepare($sql);

        foreach ($params as $k => $v) {
            $stmt->bindValue($k, $v);
        }
        $stmt->bindValue(':limit', $limit, PDO::PARAM_INT);
        $stmt->bindValue(':offset', $offset, PDO::PARAM_INT);
        $stmt->execute();

        return [
            'total_records' => $totalRecords,
            'limit'         => $limit,
            'offset'        => $offset,
            'records'       => $stmt->fetchAll()
        ];
    }

    /**
     * Retrieve a prediction record by its ID.
     */
    public function getById(int $id): ?Prediction
    {
        $stmt = $this->pdo->prepare('SELECT * FROM predictions WHERE id = :id LIMIT 1');
        $stmt->execute([':id' => $id]);
        $row = $stmt->fetch();

        return $row ? Prediction::fromArray($row) : null;
    }

    /**
     * Retrieve a prediction by building, meter, year, and month.
     */
    public function getByMonthAndYear(string $buildingId, string $meterId, int $year, int $month): ?Prediction
    {
        $stmt = $this->pdo->prepare('
            SELECT * FROM predictions
            WHERE building_id = :building_id
              AND meter_id = :meter_id
              AND prediction_year = :year
              AND prediction_month = :month
            LIMIT 1
        ');
        $stmt->execute([
            ':building_id' => trim($buildingId),
            ':meter_id'    => trim($meterId),
            ':year'        => $year,
            ':month'       => $month
        ]);
        $row = $stmt->fetch();

        return $row ? Prediction::fromArray($row) : null;
    }

    /**
     * Retrieve predictions for a specific calendar year.
     *
     * @return array<int, array<string, mixed>>
     */
    public function getByYear(int $year): array
    {
        $stmt = $this->pdo->prepare('
            SELECT * FROM predictions
            WHERE prediction_year = :year
            ORDER BY prediction_month ASC
        ');
        $stmt->execute([':year' => $year]);

        return $stmt->fetchAll();
    }

    /**
     * Retrieve full details of a prediction including actual vs predicted comparison
     * if historical energy data exists for that month.
     *
     * @return array<string, mixed>|null
     */
    public function getPredictionDetails(int $id): ?array
    {
        $prediction = $this->getById($id);
        if (!$prediction) {
            return null;
        }

        $details = $prediction->toArray();

        // Check if actual historical consumption exists in energy_data
        $stmt = $this->pdo->prepare('
            SELECT id, consumption_kwh, record_date
            FROM energy_data
            WHERE building_id = :building_id
              AND meter_id = :meter_id
              AND year = :year
              AND month = :month
            LIMIT 1
        ');
        $stmt->execute([
            ':building_id' => $prediction->building_id,
            ':meter_id'    => $prediction->meter_id,
            ':year'        => $prediction->prediction_year,
            ':month'       => $prediction->prediction_month
        ]);
        $actual = $stmt->fetch();

        if ($actual) {
            $actualKwh = (float)$actual['consumption_kwh'];
            $predKwh = $prediction->predicted_consumption_kwh;
            $diffKwh = $predKwh - $actualKwh;
            $absErrorKwh = abs($diffKwh);
            $pctError = $actualKwh > 0 ? round(($absErrorKwh / $actualKwh) * 100, 2) : 0.0;

            $details['comparison'] = [
                'has_actual'             => true,
                'actual_energy_data_id'  => (int)$actual['id'],
                'actual_consumption_kwh' => $actualKwh,
                'error_kwh'              => round($diffKwh, 3),
                'absolute_error_kwh'     => round($absErrorKwh, 3),
                'percentage_error_pct'   => $pctError
            ];
        } else {
            $details['comparison'] = [
                'has_actual' => false,
                'note'       => 'No historical meter observation recorded for this future date.'
            ];
        }

        return $details;
    }

    /**
     * Save an ML model prediction record to the database (legacy / direct insert).
     *
     * @param array<string, mixed> $data
     * @throws InvalidArgumentException If validation fails
     */
    public function savePrediction(array $data): Prediction
    {
        return $this->saveOrUpdatePrediction($data);
    }

    /**
     * Save or update an ML model prediction record idempotently.
     * Prevents duplicate rows on retry by performing an upsert on (building_id, meter_id, prediction_year, prediction_month).
     *
     * @param array<string, mixed> $data
     * @throws InvalidArgumentException If validation fails
     */
    public function saveOrUpdatePrediction(array $data): Prediction
    {
        $validator = new Validation();
        $validator->required('prediction_year', $data['prediction_year'] ?? null)
                  ->year('prediction_year', $data['prediction_year'] ?? null)
                  ->required('prediction_month', $data['prediction_month'] ?? null)
                  ->month('prediction_month', $data['prediction_month'] ?? null)
                  ->required('predicted_consumption_kwh', $data['predicted_consumption_kwh'] ?? null)
                  ->consumption('predicted_consumption_kwh', $data['predicted_consumption_kwh'] ?? null)
                  ->required('model_name', $data['model_name'] ?? null)
                  ->stringLength('model_name', $data['model_name'] ?? null, 2, 100);

        if (!$validator->isValid()) {
            throw new InvalidArgumentException(implode(' ', $validator->getFlattenedErrors()));
        }

        $buildingId = !empty($data['building_id']) ? trim((string)$data['building_id']) : DEFAULT_BUILDING_ID;
        $meterId = !empty($data['meter_id']) ? trim((string)$data['meter_id']) : DEFAULT_METER_ID;
        $year = (int)$data['prediction_year'];
        $month = (int)$data['prediction_month'];
        $predictedKwh = (float)$data['predicted_consumption_kwh'];
        $modelName = trim((string)$data['model_name']);
        $modelVersion = !empty($data['model_version']) ? trim((string)$data['model_version']) : 'v2.0.0';
        $predictionDate = !empty($data['prediction_date'])
            ? (string)$data['prediction_date']
            : sprintf('%04d-%02d-01', $year, $month);
        $notes = !empty($data['notes']) ? trim((string)$data['notes']) : null;

        // Upsert query using ON DUPLICATE KEY UPDATE
        $sql = '
            INSERT INTO predictions (
                building_id, meter_id, prediction_date, prediction_month,
                prediction_year, predicted_consumption_kwh, model_name,
                model_version, notes
            ) VALUES (
                :building_id, :meter_id, :prediction_date, :prediction_month,
                :prediction_year, :predicted_consumption_kwh, :model_name,
                :model_version, :notes
            )
            ON DUPLICATE KEY UPDATE
                prediction_date           = VALUES(prediction_date),
                predicted_consumption_kwh = VALUES(predicted_consumption_kwh),
                model_name                = VALUES(model_name),
                model_version             = VALUES(model_version),
                notes                     = VALUES(notes)
        ';

        $stmt = $this->pdo->prepare($sql);
        $stmt->execute([
            ':building_id'               => $buildingId,
            ':meter_id'                  => $meterId,
            ':prediction_date'           => $predictionDate,
            ':prediction_month'          => $month,
            ':prediction_year'           => $year,
            ':predicted_consumption_kwh' => $predictedKwh,
            ':model_name'                => $modelName,
            ':model_version'             => $modelVersion,
            ':notes'                     => $notes,
        ]);

        $record = $this->getByMonthAndYear($buildingId, $meterId, $year, $month);
        if (!$record) {
            throw new RuntimeException('Failed to retrieve newly created or updated prediction record.');
        }

        return $record;
    }

    /**
     * Executes the Python ML prediction service and persists the resulting forecasts in MySQL.
     *
     * @param int $year Target start year
     * @param int $month Target start month
     * @param int $periods Horizon in months (1..12)
     * @param string|null $buildingId Building identifier
     * @param string|null $meterId Meter identifier
     * @param string|null $notes Optional custom user notes
     * @return array Standardized generation response with persisted records
     */
    public function generateAndSavePrediction(
        int $year,
        int $month,
        int $periods = 1,
        ?string $buildingId = null,
        ?string $meterId = null,
        ?string $notes = null
    ): array {
        $bridge = $this->pythonBridge ?? new PythonPredictionBridge();

        // 1. Invoke Python ML service
        $mlResult = $bridge->predict($year, $month, $periods, $buildingId, $meterId);

        // 2. Persist each predicted month into MySQL
        $savedRecords = [];
        $modelName = (string)($mlResult['model_name'] ?? 'Harmonic Seasonal Linear Regression');
        $modelVersion = (string)($mlResult['model_version'] ?? '2.0.0');
        $targetBuildingId = (string)($mlResult['building_id'] ?? DEFAULT_BUILDING_ID);
        $targetMeterId = (string)($mlResult['meter_id'] ?? DEFAULT_METER_ID);

        $defaultNotes = $notes ?? (string)($mlResult['notes'] ?? 'Generated by EnerVision ML Prediction Service');

        foreach ($mlResult['predictions'] as $predItem) {
            $recordData = [
                'building_id'               => $targetBuildingId,
                'meter_id'                  => $targetMeterId,
                'prediction_date'           => $predItem['prediction_date'],
                'prediction_year'           => (int)$predItem['prediction_year'],
                'prediction_month'          => (int)$predItem['prediction_month'],
                'predicted_consumption_kwh' => (float)$predItem['predicted_consumption_kwh'],
                'model_name'                => $modelName,
                'model_version'             => $modelVersion,
                'notes'                     => $defaultNotes,
            ];

            $saved = $this->saveOrUpdatePrediction($recordData);
            $savedRecords[] = $saved->toArray();
        }

        return [
            'status'                  => 'success',
            'building_id'             => $targetBuildingId,
            'meter_id'                => $targetMeterId,
            'model_name'              => $modelName,
            'model_version'           => $modelVersion,
            'forecast_horizon_months' => $periods,
            'generated_count'         => count($savedRecords),
            'predictions'             => $savedRecords,
            'ml_metadata'             => [
                'target_variable'      => $mlResult['target_variable'] ?? 'consumption_kwh',
                'units'                => $mlResult['units'] ?? 'kWh',
                'generation_timestamp' => $mlResult['generation_timestamp'] ?? date('c'),
                'validation'           => $mlResult['validation'] ?? []
            ],
            'notes'                   => $defaultNotes
        ];
    }

    /**
     * Delete a prediction record by its ID.
     */
    public function delete(int $id): bool
    {
        $existing = $this->getById($id);
        if (!$existing) {
            throw new InvalidArgumentException("Prediction with ID {$id} not found.");
        }

        $stmt = $this->pdo->prepare('DELETE FROM predictions WHERE id = :id');
        $stmt->execute([':id' => $id]);

        return $stmt->rowCount() > 0;
    }
}
