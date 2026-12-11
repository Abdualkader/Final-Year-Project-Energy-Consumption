<?php
/**
 * EnerVision — Standardized API Response Formatter
 *
 * Provides uniform JSON response formatting for all backend endpoints.
 */

declare(strict_types=1);

class Response
{
    /**
     * Send a standardized JSON response.
     *
     * @param array<string, mixed> $payload
     * @param int $statusCode
     */
    public static function json(array $payload, int $statusCode = 200): void
    {
        if (!headers_sent()) {
            http_response_code($statusCode);
            header('Content-Type: application/json; charset=UTF-8');
            header('X-Content-Type-Options: nosniff');
        }

        echo json_encode($payload, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT | JSON_INVALID_UTF8_SUBSTITUTE);
        exit;
    }

    /**
     * Send a successful JSON response.
     *
     * @param mixed $data Response payload data
     * @param string $message Success message
     * @param int $statusCode HTTP status code (default 200)
     */
    public static function success(mixed $data = null, string $message = 'Operation completed successfully.', int $statusCode = 200): void
    {
        $payload = [
            'success' => true,
            'message' => $message,
            'data'    => $data,
        ];

        self::json($payload, $statusCode);
    }

    /**
     * Send an error JSON response.
     *
     * @param string $message Error message
     * @param array<string|int, string> $errors Specific validation or processing errors
     * @param int $statusCode HTTP status code (default 400)
     */
    public static function error(string $message = 'An error occurred while processing your request.', array $errors = [], int $statusCode = 400): void
    {
        // Sanitize 500-level internal server errors to prevent information disclosure (paths, SQL, credentials)
        if ($statusCode >= 500) {
            if (isset($errors['exception'])) {
                $rawEx = is_string($errors['exception']) ? $errors['exception'] : json_encode($errors['exception']);
                error_log('[EnerVision Server Exception Sanitized] ' . $rawEx);
                unset($errors['exception']);
                $errors['error_type'] = 'InternalServerError';
            }
        }

        $payload = [
            'success' => false,
            'message' => $message,
            'errors'  => $errors,
        ];

        self::json($payload, $statusCode);
    }
}
