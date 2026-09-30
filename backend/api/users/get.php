<?php
/**
 * EnerVision API — Get User(s)
 *
 * GET /backend/api/users/get.php
 * Parameters:
 * - email: (string) Find single user by email
 * - id: (int) Find single user by primary key ID
 * - If neither provided, returns all registered users (passwords excluded)
 */

declare(strict_types=1);

require_once __DIR__ . '/../../config/database.php';
require_once __DIR__ . '/../../services/UserService.php';
require_once __DIR__ . '/../../utils/response.php';
require_once __DIR__ . '/../../utils/validation.php';

try {
    $params = Validation::parseRequestInput();
    $service = new UserService();

    // 1. Find by email
    if (!empty($params['email'])) {
        $validator = new Validation();
        $validator->email('email', $params['email']);
        if (!$validator->isValid()) {
            Response::error('Invalid email parameter.', $validator->getFlattenedErrors(), 422);
        }

        $user = $service->findByEmail((string)$params['email']);
        if (!$user) {
            Response::error(sprintf("User with email '%s' not found.", (string)$params['email']), [], 404);
        }

        Response::success($user->toArray(false), 'User retrieved successfully.');
    }

    // 2. Find by ID
    if (!empty($params['id'])) {
        $validator = new Validation();
        $validator->id('id', $params['id']);
        if (!$validator->isValid()) {
            Response::error('Invalid ID parameter.', $validator->getFlattenedErrors(), 422);
        }

        $user = $service->findById((int)$params['id']);
        if (!$user) {
            Response::error(sprintf('User with ID %d not found.', (int)$params['id']), [], 404);
        }

        Response::success($user->toArray(false), 'User retrieved successfully.');
    }

    // 3. Return all users
    $users = $service->getAllUsers();
    Response::success($users, sprintf('Retrieved %d users.', count($users)));

} catch (Throwable $e) {
    error_log('[EnerVision API Error] ' . $e->getMessage());
    Response::error('Failed to retrieve user data.', ['exception' => $e->getMessage()], 500);
}
