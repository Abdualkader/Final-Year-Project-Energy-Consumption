<?php
/**
 * EnerVision — Report Model
 *
 * Represents an analytical summary or comparison report entity.
 */

declare(strict_types=1);

class Report
{
    public ?int $id;
    public string $building_id;
    public string $report_title;
    public string $report_type;
    public string $start_date;
    public string $end_date;
    public ?string $summary_text;
    public ?int $created_by;
    public ?string $created_at;

    public function __construct(
        string $building_id,
        string $report_title,
        string $report_type,
        string $start_date,
        string $end_date,
        ?string $summary_text = null,
        ?int $created_by = null,
        ?int $id = null,
        ?string $created_at = null
    ) {
        $this->id = $id;
        $this->building_id = $building_id;
        $this->report_title = $report_title;
        $this->report_type = $report_type;
        $this->start_date = $start_date;
        $this->end_date = $end_date;
        $this->summary_text = $summary_text;
        $this->created_by = $created_by;
        $this->created_at = $created_at;
    }

    /**
     * Instantiate model from database associative array.
     */
    public static function fromArray(array $row): self
    {
        return new self(
            building_id: (string)($row['building_id'] ?? DEFAULT_BUILDING_ID),
            report_title: (string)($row['report_title'] ?? 'Energy Report'),
            report_type: (string)($row['report_type'] ?? 'monthly_summary'),
            start_date: (string)($row['start_date'] ?? ''),
            end_date: (string)($row['end_date'] ?? ''),
            summary_text: isset($row['summary_text']) ? (string)$row['summary_text'] : null,
            created_by: isset($row['created_by']) ? (int)$row['created_by'] : null,
            id: isset($row['id']) ? (int)$row['id'] : null,
            created_at: isset($row['created_at']) ? (string)$row['created_at'] : null
        );
    }

    /**
     * Convert model instance to associative array.
     */
    public function toArray(): array
    {
        return [
            'id'           => $this->id,
            'building_id'  => $this->building_id,
            'report_title' => $this->report_title,
            'report_type'  => $this->report_type,
            'start_date'   => $this->start_date,
            'end_date'     => $this->end_date,
            'summary_text' => $this->summary_text,
            'created_by'   => $this->created_by,
            'created_at'   => $this->created_at,
        ];
    }
}

