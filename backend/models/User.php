<?php
/**
 * EnerVision — User Model
 *
 * Represents an authenticated system user entity.
 */

declare(strict_types=1);

class User
{
    public ?int $id;
    public string $name;
    public string $email;
    public string $password;
    public string $role;
    public ?string $created_at;
    public ?string $updated_at;

    public function __construct(
        string $name = '',
        string $email = '',
        string $password = '',
        string $role = 'user',
        ?int $id = null,
        ?string $created_at = null,
        ?string $updated_at = null
    ) {
        $this->id = $id;
        $this->name = $name;
        $this->email = $email;
        $this->password = $password;
        $this->role = $role;
        $this->created_at = $created_at;
        $this->updated_at = $updated_at;
    }

    /**
     * Instantiate model from database associative array.
     */
    public static function fromArray(array $row): self
    {
        return new self(
            name: (string)($row['name'] ?? ''),
            email: (string)($row['email'] ?? ''),
            password: (string)($row['password'] ?? ''),
            role: (string)($row['role'] ?? 'user'),
            id: isset($row['id']) ? (int)$row['id'] : null,
            created_at: $row['created_at'] ?? null,
            updated_at: $row['updated_at'] ?? null
        );
    }

    /**
     * Convert model to associative array, masking password by default.
     */
    public function toArray(bool $includePassword = false): array
    {
        $data = [
            'id'         => $this->id,
            'name'       => $this->name,
            'email'      => $this->email,
            'role'       => $this->role,
            'created_at' => $this->created_at,
            'updated_at' => $this->updated_at,
        ];

        if ($includePassword) {
            $data['password'] = $this->password;
        }

        return $data;
    }
}
