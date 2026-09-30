<?php
/**
 * EnerVision — User Service
 *
 * Encapsulates user retrieval, creation, password verification, and authentication checks.
 */

declare(strict_types=1);

require_once __DIR__ . '/../config/database.php';
require_once __DIR__ . '/../models/User.php';
require_once __DIR__ . '/../utils/validation.php';

class UserService
{
    private PDO $pdo;

    public function __construct(?PDO $pdo = null)
    {
        $this->pdo = $pdo ?? Database::getConnection();
    }

    /**
     * Find a user by their unique email address.
     */
    public function findByEmail(string $email): ?User
    {
        $stmt = $this->pdo->prepare('
            SELECT id, name, email, password, role, created_at, updated_at
            FROM users
            WHERE email = :email
            LIMIT 1
        ');
        $stmt->execute([':email' => trim($email)]);
        $row = $stmt->fetch();

        return $row ? User::fromArray($row) : null;
    }

    /**
     * Find a user by their primary key ID.
     */
    public function findById(int $id): ?User
    {
        $stmt = $this->pdo->prepare('
            SELECT id, name, email, password, role, created_at, updated_at
            FROM users
            WHERE id = :id
            LIMIT 1
        ');
        $stmt->execute([':id' => $id]);
        $row = $stmt->fetch();

        return $row ? User::fromArray($row) : null;
    }

    /**
     * Check if an email address is already registered.
     */
    public function emailExists(string $email, ?int $excludeId = null): bool
    {
        $sql = 'SELECT COUNT(*) FROM users WHERE email = :email';
        $params = [':email' => trim($email)];

        if ($excludeId !== null) {
            $sql .= ' AND id != :exclude_id';
            $params[':exclude_id'] = $excludeId;
        }

        $stmt = $this->pdo->prepare($sql);
        $stmt->execute($params);

        return (int)$stmt->fetchColumn() > 0;
    }

    /**
     * Create a new user with secure BCrypt password hashing.
     *
     * @param array<string, mixed> $data
     * @throws InvalidArgumentException If validation fails or email exists
     */
    public function create(array $data): User
    {
        $validator = new Validation();
        $validator->required('name', $data['name'] ?? null)
                  ->stringLength('name', $data['name'] ?? null, 2, 100)
                  ->required('email', $data['email'] ?? null)
                  ->email('email', $data['email'] ?? null)
                  ->required('password', $data['password'] ?? null)
                  ->stringLength('password', $data['password'] ?? null, 8, 100)
                  ->inArray('role', $data['role'] ?? 'user', ['admin', 'user']);

        if (!$validator->isValid()) {
            throw new InvalidArgumentException(implode(' ', $validator->getFlattenedErrors()));
        }

        $email = trim((string)$data['email']);
        if ($this->emailExists($email)) {
            throw new InvalidArgumentException("A user with email '{$email}' already exists.");
        }

        $passwordHash = password_hash((string)$data['password'], PASSWORD_BCRYPT, ['cost' => 10]);
        $role = $data['role'] ?? 'user';
        $name = trim((string)$data['name']);

        $stmt = $this->pdo->prepare('
            INSERT INTO users (name, email, password, role)
            VALUES (:name, :email, :password, :role)
        ');
        $stmt->execute([
            ':name'     => $name,
            ':email'    => $email,
            ':password' => $passwordHash,
            ':role'     => $role,
        ]);

        $newId = (int)$this->pdo->lastInsertId();
        $user = $this->findById($newId);

        if (!$user) {
            throw new RuntimeException('Failed to retrieve newly created user record.');
        }

        return $user;
    }

    /**
     * Verify credentials against BCrypt password hash.
     */
    public function verifyCredentials(string $email, string $password): ?User
    {
        $user = $this->findByEmail($email);
        if (!$user) {
            return null;
        }

        if (password_verify($password, $user->password)) {
            return $user;
        }

        return null;
    }

    /**
     * Retrieve all users (without password hashes).
     *
     * @return array<int, array<string, mixed>>
     */
    public function getAllUsers(): array
    {
        $stmt = $this->pdo->query('
            SELECT id, name, email, role, created_at, updated_at
            FROM users
            ORDER BY id ASC
        ');
        return $stmt->fetchAll();
    }
}
