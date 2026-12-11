<?php
/**
 * EnerVision API — Authentication Login Controller
 *
 * POST /backend/api/auth/login.php
 *
 * Authenticates user credentials via UserService and establishes a secure PHP session.
 */

declare(strict_types=1);

require_once __DIR__ . '/../../config/database.php';
require_once __DIR__ . '/../../services/UserService.php';
require_once __DIR__ . '/../../middleware/auth.php';
require_once __DIR__ . '/../../utils/response.php';
require_once __DIR__ . '/../../utils/validation.php';

if (($_SERVER['REQUEST_METHOD'] ?? 'GET') !== 'POST') {
    Response::error('Method Not Allowed. POST is required.', [], 405);
}

try {
    $input = Validation::parseRequestInput();

    $validator = new Validation();
    $validator->required('email', $input['email'] ?? null)
              ->email('email', $input['email'] ?? null)
              ->required('password', $input['password'] ?? null);

    if (!$validator->isValid()) {
        Response::error('Validation failed.', $validator->getFlattenedErrors(), 422);
    }

    $email = trim((string)$input['email']);
    $password = (string)$input['password'];

    $userService = new UserService();
    $user = $userService->verifyCredentials($email, $password);

    if (!$user) {
        Response::error('Invalid email address or password.', ['auth' => 'Credentials do not match our records.'], 401);
    }

    // Set secure server-side session
    AuthMiddleware::login($user);

    Response::success(
        $user->toArray(false),
        sprintf('Welcome back, %s! Signed in successfully.', $user->name)
    );

} catch (Throwable $e) {
    error_log('[EnerVision Auth Login Error] ' . $e->getMessage());
    Response::error('An error occurred during authentication.', ['error_type' => 'InternalServerError'], 500);
}

