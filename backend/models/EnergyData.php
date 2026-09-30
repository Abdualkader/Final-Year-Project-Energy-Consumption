<?php
/**
 * EnerVision — EnergyData Model
 *
 * Represents a monthly electricity consumption observation record for a building.
 */

declare(strict_types=1);

class EnergyData
{
    public ?int $id;
    public string $building_id;
    public string $meter_id;
    public string $record_date;
    public int $month;
    public int $year;
    public float $consumption_kwh;
    public ?float $mean_hourly_kwh;
    public ?float $peak_demand_kwh;
    public ?float $min_hourly_kwh;
    public ?float $std_hourly_kwh;
    public ?int $hours_count;
    public ?int $time_index;
    public ?string $created_at;

    public function __construct(
        string $building_id,
        string $meter_id,
        string $record_date,
        int $month,
        int $year,
        float $consumption_kwh,
        ?float $mean_hourly_kwh = null,
        ?float $peak_demand_kwh = null,
        ?float $min_hourly_kwh = null,
        ?float $std_hourly_kwh = null,
        ?int $hours_count = null,
        ?int $time_index = null,
        ?int $id = null,
        ?string $created_at = null
    ) {
        $this->id = $id;
        $this->building_id = $building_id;
        $this->meter_id = $meter_id;
        $this->record_date = $record_date;
        $this->month = $month;
        $this->year = $year;
        $this->consumption_kwh = $consumption_kwh;
        $this->mean_hourly_kwh = $mean_hourly_kwh;
        $this->peak_demand_kwh = $peak_demand_kwh;
        $this->min_hourly_kwh = $min_hourly_kwh;
        $this->std_hourly_kwh = $std_hourly_kwh;
        $this->hours_count = $hours_count;
        $this->time_index = $time_index;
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
            record_date: (string)($row['record_date'] ?? ''),
            month: (int)($row['month'] ?? 0),
            year: (int)($row['year'] ?? 0),
            consumption_kwh: (float)($row['consumption_kwh'] ?? 0.0),
            mean_hourly_kwh: isset($row['mean_hourly_kwh']) ? (float)$row['mean_hourly_kwh'] : null,
            peak_demand_kwh: isset($row['peak_demand_kwh']) ? (float)$row['peak_demand_kwh'] : null,
            min_hourly_kwh: isset($row['min_hourly_kwh']) ? (float)$row['min_hourly_kwh'] : null,
            std_hourly_kwh: isset($row['std_hourly_kwh']) ? (float)$row['std_hourly_kwh'] : null,
            hours_count: isset($row['hours_count']) ? (int)$row['hours_count'] : null,
            time_index: isset($row['time_index']) ? (int)$row['time_index'] : null,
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
            'id'              => $this->id,
            'building_id'     => $this->building_id,
            'meter_id'        => $this->meter_id,
            'record_date'     => $this->record_date,
            'month'           => $this->month,
            'year'            => $this->year,
            'consumption_kwh' => $this->consumption_kwh,
            'mean_hourly_kwh' => $this->mean_hourly_kwh,
            'peak_demand_kwh' => $this->peak_demand_kwh,
            'min_hourly_kwh'  => $this->min_hourly_kwh,
            'std_hourly_kwh'  => $this->std_hourly_kwh,
            'hours_count'     => $this->hours_count,
            'time_index'      => $this->time_index,
            'created_at'      => $this->created_at,
        ];
    }
}
