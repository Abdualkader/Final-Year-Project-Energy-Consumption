<?php
/**
 * EnerVision — Input Validation Engine
 *
 * Provides comprehensive data validation for API requests, parameters, and entities.
 */

declare(strict_types=1);

class Validation
{
    private array $errors = [];

    /**
     * Check if a required field is present and non-empty.
     */
    public function required(string $field, mixed $value, string $label = ''): self
    {
        $label = $label ?: ucfirst(str_replace('_', ' ', $field));
        if ($value === null || (is_string($value) && trim($value) === '') || (is_array($value) && empty($value))) {
            $this->addError($field, "The {$label} field is required.");
        }
        return $this;
    }

    /**
     * Validate an integer ID.
     */
    public function id(string $field, mixed $value, string $label = 'ID'): self
    {
        if ($value === null || $value === '') {
            return $this;
        }

        if (!filter_var($value, FILTER_VALIDATE_INT) || (int)$value <= 0) {
            $this->addError($field, "The {$label} must be a valid positive integer.");
        }
        return $this;
    }

    /**
     * Validate an email address.
     */
    public function email(string $field, mixed $value): self
    {
        if ($value === null || $value === '') {
            return $this;
        }

        $email = trim((string)$value);
        if (!filter_var($email, FILTER_VALIDATE_EMAIL) || strlen($email) > 150) {
            $this->addError($field, "The email address is invalid.");
        }
        return $this;
    }

    /**
     * Validate calendar year.
     */
    public function year(string $field, mixed $value, int $min = 2000, int $max = 2100): self
    {
        if ($value === null || $value === '') {
            return $this;
        }

        if (!filter_var($value, FILTER_VALIDATE_INT) || (int)$value < $min || (int)$value > $max) {
            $this->addError($field, "The year must be an integer between {$min} and {$max}.");
        }
        return $this;
    }

    /**
     * Validate calendar month (1–12).
     */
    public function month(string $field, mixed $value): self
    {
        if ($value === null || $value === '') {
            return $this;
        }

        if (!filter_var($value, FILTER_VALIDATE_INT) || (int)$value < 1 || (int)$value > 12) {
            $this->addError($field, "The month must be an integer between 1 and 12.");
        }
        return $this;
    }

    /**
     * Validate standard date format (YYYY-MM-DD).
     */
    public function date(string $field, mixed $value, string $format = 'Y-m-d'): self
    {
        if ($value === null || $value === '') {
            return $this;
        }

        $d = DateTime::createFromFormat($format, (string)$value);
        if (!$d || $d->format($format) !== (string)$value) {
            $this->addError($field, "The {$field} must be a valid date in {$format} format.");
        }
        return $this;
    }

    /**
     * Validate numeric energy consumption (kWh).
     */
    public function consumption(string $field, mixed $value, float $min = 0.0, float $max = 10000000.0): self
    {
        if ($value === null || $value === '') {
            return $this;
        }

        if (!is_numeric($value)) {
            $this->addError($field, "The consumption value must be numeric.");
            return $this;
        }

        $val = (float)$value;
        if ($val < $min) {
            $this->addError($field, "The consumption value cannot be negative.");
        } elseif ($val > $max) {
            $this->addError($field, "The consumption value exceeds the allowable realistic limit ({$max} kWh).");
        }
        return $this;
    }

    /**
     * Validate numeric metric (e.g. peak demand, mean hourly).
     */
    public function numeric(string $field, mixed $value, ?float $min = null, ?float $max = null): self
    {
        if ($value === null || $value === '') {
            return $this;
        }

        if (!is_numeric($value)) {
            $this->addError($field, "The {$field} must be a valid numeric value.");
            return $this;
        }

        $val = (float)$value;
        if ($min !== null && $val < $min) {
            $this->addError($field, "The {$field} cannot be less than {$min}.");
        }
        if ($max !== null && $val > $max) {
            $this->addError($field, "The {$field} cannot exceed {$max}.");
        }
        return $this;
    }

    /**
     * Validate string length.
     */
    public function stringLength(string $field, mixed $value, int $min = 1, int $max = 255): self
    {
        if ($value === null || $value === '') {
            return $this;
        }

        $len = mb_strlen(trim((string)$value));
        if ($len < $min || $len > $max) {
            $this->addError($field, "The {$field} must be between {$min} and {$max} characters.");
        }
        return $this;
    }

    /**
     * Validate an enum/whitelist option.
     */
    public function inArray(string $field, mixed $value, array $allowed): self
    {
        if ($value === null || $value === '') {
            return $this;
        }

        if (!in_array($value, $allowed, true)) {
            $this->addError($field, "The selected {$field} is invalid. Allowed: " . implode(', ', $allowed));
        }
        return $this;
    }

    /**
     * Add error message.
     */
    public function addError(string $field, string $message): void
    {
        if (!isset($this->errors[$field])) {
            $this->errors[$field] = [];
        }
        $this->errors[$field][] = $message;
    }

    /**
     * Check if validation passed.
     */
    public function isValid(): bool
    {
        return empty($this->errors);
    }

    /**
     * Get all accumulated validation errors.
     *
     * @return array<string, array<int, string>>
     */
    public function getErrors(): array
    {
        return $this->errors;
    }

    /**
     * Get a flattened list of error messages.
     *
     * @return array<int, string>
     */
    public function getFlattenedErrors(): array
    {
        $flattened = [];
        foreach ($this->errors as $fieldErrors) {
            foreach ($fieldErrors as $msg) {
                $flattened[] = $msg;
            }
        }
        return $flattened;
    }

    /**
     * Helper to parse and sanitize request input (supports JSON body and POST).
     *
     * @return array<string, mixed>
     */
    public static function parseRequestInput(): array
    {
        $contentType = $_SERVER['CONTENT_TYPE'] ?? '';
        $raw = (php_sapi_name() !== 'cli') ? (file_get_contents('php://input') ?: '') : '';

        $input = [];
        if (str_contains($contentType, 'application/json') || (!empty($raw) && str_starts_with(trim($raw), '{'))) {
            $decoded = json_decode($raw, true);
            if (is_array($decoded)) {
                $input = $decoded;
            }
        }

        // Merge with $_POST and $_GET
        $input = array_merge($_GET, $_POST, $input);

        // Sanitize string values
        array_walk_recursive($input, function (&$val) {
            if (is_string($val)) {
                $val = trim($val);
            }
        });

        return $input;
    }
}
