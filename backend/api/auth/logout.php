<?php
/**
 * EnerVision API — Authentication Logout Controller
 *
 * POST / GET /backend/api/auth/logout.php
 *
 * Terminates the active PHP session.
 */

declare(strict_types=1);

require_once __DIR__ . '/../../middleware/auth.php';
require_once __DIR__ . '/../../utils/response.php';

try {
    AuthMiddleware::logout();
    Response::success([], 'Successfully signed out.');
} catch (Throwable $e) {
    error_log('[EnerVision Auth Logout Error] ' . $e->getMessage());
    Response::error('Failed to log out.', ['exception' => $e->getMessage()], 500);
}

