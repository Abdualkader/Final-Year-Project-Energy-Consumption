<?php
/**
 * EnerVision — Prediction Model
 *
 * Represents an ML-generated monthly electricity consumption prediction.
 */

declare(strict_types=1);

class Prediction
{
    public ?int $id;
    public string $building_id;
    public string $meter_id;
    public string $prediction_date;
    public int $prediction_month;
    public int $prediction_year;
    public float $predicted_consumption_kwh;
    public string $model_name;
    public string $model_version;
    public ?string $notes;
    public ?string $created_at;

    public function __construct(
        string $building_id,
        string $meter_id,
        string $prediction_date,
        int $prediction_month,
        int $prediction_year,
        float $predicted_consumption_kwh,
        string $model_name,
        string $model_version = 'v1.0.0',
        ?string $notes = null,
        ?int $id = null,
        ?string $created_at = null
    ) {
        $this->id = $id;
        $this->building_id = $building_id;
        $this->meter_id = $meter_id;
        $this->prediction_date = $prediction_date;
        $this->prediction_month = $prediction_month;
        $this->prediction_year = $prediction_year;
        $this->predicted_consumption_kwh = $predicted_consumption_kwh;
        $this->model_name = $model_name;
        $this->model_version = $model_version;
        $this->notes = $notes;
        $this->created_at = $created_at;
    }

    /**
     * Instantiate model from database record.
     */
    public static function fromArray(array $row): self
    {
        return new self(
            building_id: (string)($row['building_id'] ?? DEFAULT_BUILDING_ID),
            meter_id: (string)($row['meter_id'] ?? DEFAULT_METER_ID),
            prediction_date: (string)($row['prediction_date'] ?? ''),
            prediction_month: (int)($row['prediction_month'] ?? 0),
            prediction_year: (int)($row['prediction_year'] ?? 0),
            predicted_consumption_kwh: (float)($row['predicted_consumption_kwh'] ?? 0.0),
            model_name: (string)($row['model_name'] ?? 'Unknown'),
            model_version: (string)($row['model_version'] ?? 'v1.0.0'),
            notes: $row['notes'] ?? null,
            id: isset($row['id']) ? (int)$row['id'] : null,
            created_at: $row['created_at'] ?? null
        );
    }

    /**
     * Convert to array representation.
     */
    public function toArray(): array
    {
        return [
            'id'                        => $this->id,
            'building_id'               => $this->building_id,
            'meter_id'                  => $this->meter_id,
            'prediction_date'           => $this->prediction_date,
            'prediction_month'          => $this->prediction_month,
            'prediction_year'           => $this->prediction_year,
            'predicted_consumption_kwh' => $this->predicted_consumption_kwh,
            'model_name'                => $this->model_name,
            'model_version'             => $this->model_version,
            'notes'                     => $this->notes,
            'created_at'                => $this->created_at,
        ];
    }
}
