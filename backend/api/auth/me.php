<?php
/**
 * EnerVision API — Current Authenticated User Controller
 *
 * GET /backend/api/auth/me.php
 *
 * Returns the currently active session user or an unauthenticated status.
 */

declare(strict_types=1);

require_once __DIR__ . '/../../middleware/auth.php';
require_once __DIR__ . '/../../utils/response.php';

try {
    if (AuthMiddleware::check()) {
        $user = AuthMiddleware::user();
        Response::success([
            'authenticated' => true,
            'user'          => $user
        ], 'User session is active.');
    } else {
        Response::success([
            'authenticated' => false,
            'user'          => null
        ], 'No active user session found.');
    }
} catch (Throwable $e) {
    error_log('[EnerVision Auth Me Error] ' . $e->getMessage());
    Response::error('Failed to retrieve session status.', ['error_type' => 'InternalServerError'], 500);
}

