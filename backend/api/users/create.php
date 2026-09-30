<?php
/**
 * EnerVision API — Create User
 *
 * POST /backend/api/users/create.php
 */

declare(strict_types=1);

require_once __DIR__ . '/../../config/database.php';
require_once __DIR__ . '/../../services/UserService.php';
require_once __DIR__ . '/../../utils/response.php';
require_once __DIR__ . '/../../utils/validation.php';

if (($_SERVER['REQUEST_METHOD'] ?? 'GET') !== 'POST') {
    Response::error('Method Not Allowed. Accepts POST requests only.', [], 405);
}

try {
    $input = Validation::parseRequestInput();

    $service = new UserService();
    $newUser = $service->create($input);

    Response::success(
        $newUser->toArray(false),
        sprintf("User '%s' registered successfully.", $newUser->email),
        201
    );

} catch (InvalidArgumentException $e) {
    Response::error($e->getMessage(), ['validation' => $e->getMessage()], 422);
} catch (Throwable $e) {
    error_log('[EnerVision API Error] ' . $e->getMessage());
    Response::error('Failed to create user.', ['exception' => $e->getMessage()], 500);
}
