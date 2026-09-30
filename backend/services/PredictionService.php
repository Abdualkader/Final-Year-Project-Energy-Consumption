<?php
/**
 * EnerVision — Prediction Service
 *
 * Encapsulates read/write operations for the predictions table,
 * providing the backend foundation for future machine-learning model integration.
 */

declare(strict_types=1);

require_once __DIR__ . '/../config/database.php';
require_once __DIR__ . '/../models/Prediction.php';
require_once __DIR__ . '/../utils/validation.php';

class PredictionService
{
    private PDO $pdo;

    public function __construct(?PDO $pdo = null)
    {
        $this->pdo = $pdo ?? Database::getConnection();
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
     * Save an ML model prediction record to the database.
     *
     * @param array<string, mixed> $data
     * @throws InvalidArgumentException If validation fails
     */
    public function savePrediction(array $data): Prediction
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
        $modelVersion = !empty($data['model_version']) ? trim((string)$data['model_version']) : 'v1.0.0';
        $predictionDate = !empty($data['prediction_date'])
            ? (string)$data['prediction_date']
            : sprintf('%04d-%02d-01', $year, $month);
        $notes = !empty($data['notes']) ? trim((string)$data['notes']) : null;

        $stmt = $this->pdo->prepare('
            INSERT INTO predictions (
                building_id, meter_id, prediction_date, prediction_month,
                prediction_year, predicted_consumption_kwh, model_name,
                model_version, notes
            ) VALUES (
                :building_id, :meter_id, :prediction_date, :prediction_month,
                :prediction_year, :predicted_consumption_kwh, :model_name,
                :model_version, :notes
            )
        ');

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

        $newId = (int)$this->pdo->lastInsertId();
        $record = $this->getById($newId);

        if (!$record) {
            throw new RuntimeException('Failed to retrieve newly created prediction record.');
        }

        return $record;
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
