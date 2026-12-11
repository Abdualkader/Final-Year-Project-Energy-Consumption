<?php
/**
 * EnerVision — Python Prediction Bridge Service
 *
 * Secure execution bridge connecting the PHP application layer to the Python ML inference service.
 * Enforces strict input validation, avoids shell injection vulnerabilities by piping JSON over STDIN,
 * captures and parses structured JSON responses, and conceals server paths from error outputs.
 */

declare(strict_types=1);

require_once __DIR__ . '/../config/app.php';

class PredictionExecutionException extends RuntimeException
{
    private string $errorCode;
    private array $details;

    public function __construct(string $message, string $errorCode = 'EXECUTION_ERROR', array $details = [], int $code = 0, ?Throwable $previous = null)
    {
        parent::__construct($message, $code, $previous);
        $this->errorCode = $errorCode;
        $this->details = $details;
    }

    public function getErrorCode(): string
    {
        return $this->errorCode;
    }

    public function getDetails(): array
    {
        return $this->details;
    }
}

class PythonPredictionBridge
{
    private string $pythonPath;
    private string $scriptPath;
    private int $timeoutSeconds;

    public function __construct(?string $pythonPath = null, ?string $scriptPath = null, int $timeoutSeconds = 30)
    {
        $this->pythonPath = $pythonPath ?? PYTHON_PATH;
        $this->scriptPath = $scriptPath ?? ML_PREDICTION_SCRIPT;
        $this->timeoutSeconds = max(5, $timeoutSeconds);
    }

    /**
     * Executes ML prediction for a given start month and horizon.
     *
     * @param int $year Target start year (e.g. 2018)
     * @param int $month Target start month (1..12)
     * @param int $periods Horizon in months (1..12)
     * @param string|null $buildingId Building identifier
     * @param string|null $meterId Meter identifier
     * @return array Standardized prediction response array
     * @throws InvalidArgumentException
     * @throws PredictionExecutionException
     */
    public function predict(
        int $year,
        int $month,
        int $periods = 1,
        ?string $buildingId = null,
        ?string $meterId = null
    ): array {
        $this->validateInputs($year, $month, $periods);

        $payload = [
            'year'        => $year,
            'month'       => $month,
            'periods'     => $periods,
            'building_id' => $buildingId ? trim($buildingId) : DEFAULT_BUILDING_ID,
            'meter_id'    => $meterId ? trim($meterId) : DEFAULT_METER_ID,
        ];

        return $this->executeSubprocess($payload);
    }

    /**
     * Validate request inputs prior to subprocess launch.
     */
    public function validateInputs(int $year, int $month, int $periods): void
    {
        if ($year < 2000 || $year > 2100) {
            throw new InvalidArgumentException(sprintf('Target year must be between 2000 and 2100 (got %d).', $year));
        }

        if ($month < 1 || $month > 12) {
            throw new InvalidArgumentException(sprintf('Target month must be between 1 and 12 (got %d).', $month));
        }

        if ($periods < 1 || $periods > ML_MAX_HORIZON_MONTHS) {
            throw new InvalidArgumentException(
                sprintf('Forecast horizon must be between 1 and %d months (got %d).', ML_MAX_HORIZON_MONTHS, $periods)
            );
        }

        if (!file_exists($this->scriptPath)) {
            throw new PredictionExecutionException(
                'Machine learning inference service is currently unavailable. Prediction script could not be located.',
                'MISSING_PREDICTION_SCRIPT'
            );
        }
    }

    /**
     * Executes the Python script via proc_open with JSON input over STDIN.
     * Guarantees zero command injection and clean argument handling.
     */
    protected function executeSubprocess(array $payload): array
    {
        $jsonInput = json_encode($payload, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE);
        if ($jsonInput === false) {
            throw new PredictionExecutionException('Failed to encode prediction request payload.', 'PAYLOAD_ENCODE_ERROR');
        }

        // Build command using proc_open
        $cmd = sprintf(
            '%s %s --stdin --json',
            escapeshellcmd($this->pythonPath),
            escapeshellarg($this->scriptPath)
        );

        $descriptors = [
            0 => ['pipe', 'r'], // STDIN
            1 => ['pipe', 'w'], // STDOUT
            2 => ['pipe', 'w'], // STDERR
        ];

        // Set execution directory to project root so relative paths resolve cleanly
        $cwd = dirname(__DIR__, 2);

        $process = @proc_open($cmd, $descriptors, $pipes, $cwd);
        if (!is_resource($process)) {
            error_log('[EnerVision Python Bridge] Failed to spawn process: ' . $cmd);
            throw new PredictionExecutionException(
                'Failed to launch Python prediction service.',
                'PROCESS_SPAWN_FAILED'
            );
        }

        // Write payload to STDIN
        fwrite($pipes[0], $jsonInput);
        fclose($pipes[0]);

        // Read STDOUT and STDERR
        $stdout = stream_get_contents($pipes[1]);
        fclose($pipes[1]);

        $stderr = stream_get_contents($pipes[2]);
        fclose($pipes[2]);

        $exitCode = proc_close($process);

        // Check for non-zero exit code
        if ($exitCode !== 0) {
            // Attempt to parse structured error from stdout
            $errorData = !empty($stdout) ? json_decode($stdout, true) : null;
            if (is_array($errorData) && isset($errorData['status']) && $errorData['status'] === 'error') {
                $errCode = $errorData['error_code'] ?? 'ML_SERVICE_ERROR';
                $errMsg = $errorData['message'] ?? 'Prediction service returned an error.';
                error_log(sprintf('[EnerVision Python Bridge Error] %s: %s (stderr: %s)', $errCode, $errMsg, trim($stderr)));
                throw new PredictionExecutionException($errMsg, $errCode, $errorData['details'] ?? []);
            }

            // Log detailed stderr internally without exposing internals to client
            error_log(sprintf('[EnerVision Python Bridge Failure] Exit code %d: %s', $exitCode, trim($stderr)));
            throw new PredictionExecutionException(
                'Machine learning inference service encountered an error during execution.',
                'PROCESS_NONZERO_EXIT',
                ['exit_code' => $exitCode]
            );
        }

        // Parse STDOUT as JSON
        $result = json_decode((string)$stdout, true);
        if (json_last_error() !== JSON_ERROR_NONE || !is_array($result)) {
            error_log('[EnerVision Python Bridge] Malformed JSON output: ' . substr((string)$stdout, 0, 500));
            throw new PredictionExecutionException(
                'Prediction service produced an unparseable response format.',
                'MALFORMED_OUTPUT'
            );
        }

        // Validate expected contract
        if (!isset($result['status']) || $result['status'] !== 'success') {
            $msg = $result['message'] ?? 'Unknown error in prediction service.';
            throw new PredictionExecutionException($msg, $result['error_code'] ?? 'PREDICTION_FAILED');
        }

        if (!isset($result['predictions']) || !is_array($result['predictions']) || empty($result['predictions'])) {
            throw new PredictionExecutionException(
                'Prediction service completed successfully but returned no prediction records.',
                'EMPTY_PREDICTIONS'
            );
        }

        return $result;
    }

    public function getPythonPath(): string
    {
        return $this->pythonPath;
    }

    public function getScriptPath(): string
    {
        return $this->scriptPath;
    }
}

