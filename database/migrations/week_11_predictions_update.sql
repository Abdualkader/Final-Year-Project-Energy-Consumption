-- ==============================================================================
-- EnerVision Database Migration — Week 11
-- System: Smart Web-Based Energy Consumption Prediction System
-- Purpose: Adds UNIQUE constraint on (building_id, meter_id, prediction_year, prediction_month)
--          to prevent accidental duplicate forecasts on retry and enable idempotent upserts.
-- ==============================================================================

USE `enervision`;

-- 1. Create unique index if not already present
-- Note: MySQL / MariaDB compatible syntax
SET @index_exists = (
    SELECT COUNT(1)
    FROM information_schema.statistics
    WHERE table_schema = DATABASE()
      AND table_name = 'predictions'
      AND index_name = 'unique_pred_building_meter_year_month'
);

SET @sql_stmt = IF(
    @index_exists = 0,
    'ALTER TABLE `predictions` ADD UNIQUE KEY `unique_pred_building_meter_year_month` (`building_id`, `meter_id`, `prediction_year`, `prediction_month`)',
    'SELECT "Index unique_pred_building_meter_year_month already exists" AS message'
);

PREPARE stmt FROM @sql_stmt;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

