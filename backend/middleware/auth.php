<?php
/**
 * EnerVision — Authentication & Authorization Middleware
 *
 * Provides session handling, role enforcement, and authentication guard utilities.
 */

declare(strict_types=1);

require_once __DIR__ . '/../utils/response.php';
require_once __DIR__ . '/../models/User.php';

class AuthMiddleware
{
    /**
     * Start secure PHP session if not already started.
     */
    public static function startSession(): void
    {
        if (session_status() === PHP_SESSION_NONE) {
            if (!headers_sent()) {
                $isHttps = (
                    (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') ||
                    strtolower((string)($_SERVER['HTTP_X_FORWARDED_PROTO'] ?? '')) === 'https'
                );

                @ini_set('session.cookie_httponly', '1');
                @ini_set('session.use_only_cookies', '1');

                if ($isHttps) {
                    $sameSite = getenv('COOKIE_SAMESITE') ?: 'None';
                    @ini_set('session.cookie_secure', '1');
                    @ini_set('session.cookie_samesite', $sameSite);
                } else {
                    @ini_set('session.cookie_samesite', 'Lax');
                }
            }
            @session_start();
        }
    }

    /**
     * Check if a user is currently authenticated in the active session.
     */
    public static function check(): bool
    {
        self::startSession();
        return isset($_SESSION['user']) && !empty($_SESSION['user']['id']);
    }

    /**
     * Get the currently authenticated user's session payload.
     *
     * @return array<string, mixed>|null
     */
    public static function user(): ?array
    {
        self::startSession();
        return $_SESSION['user'] ?? null;
    }

    /**
     * Require authentication; terminates request with 401 Unauthorized if unauthenticated.
     */
    public static function requireAuth(): array
    {
        if (!self::check()) {
            Response::error(
                'Unauthorized access. Please authenticate to access this resource.',
                ['auth' => 'Valid authentication session required.'],
                401
            );
        }

        return self::user() ?? [];
    }

    /**
     * Require a specific role (e.g., 'admin'); terminates with 403 Forbidden if unauthorized.
     */
    public static function requireRole(string $role): array
    {
        $user = self::requireAuth();
        if (($user['role'] ?? '') !== $role) {
            Response::error(
                'Access forbidden. Insufficient permissions for this action.',
                ['role' => "This endpoint requires '{$role}' privilege."],
                403
            );
        }

        return $user;
    }

    /**
     * Set authenticated user session.
     */
    public static function login(User $user): void
    {
        self::startSession();
        $_SESSION['user'] = $user->toArray(false);
    }

    /**
     * Terminate current authenticated session.
     */
    public static function logout(): void
    {
        self::startSession();
        $_SESSION = [];
        if (!headers_sent() && ini_get('session.use_cookies')) {
            $params = session_get_cookie_params();
            setcookie(
                session_name(),
                '',
                time() - 42000,
                $params['path'],
                $params['domain'],
                $params['secure'],
                $params['httponly']
            );
        }
        if (session_status() === PHP_SESSION_ACTIVE) {
            @session_destroy();
        }
    }
}
