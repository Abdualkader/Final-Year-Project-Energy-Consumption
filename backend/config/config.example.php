<?php
/**
 * EnerVision — Configuration Example Template
 * 
 * Copy to config.php or set via environment variables.
 */

declare(strict_types=1);

return [
    'app' => [
        'name'        => 'EnerVision',
        'version'     => '1.0.0-rc1',
        'env'         => 'development', // 'development' or 'production'
        'timezone'    => 'UTC',
    ],
    'database' => [
        'host'     => '127.0.0.1',
        'port'     => 3306,
        'database' => 'enervision',
        'username' => 'root',
        'password' => '',
        'charset'  => 'utf8mb4',
    ],
    'ml' => [
        'python_path'        => 'python',
        'default_building'   => 'Hog_office_Betsy',
        'default_meter'      => 'electricity',
        'max_horizon_months' => 12,
    ],
];

