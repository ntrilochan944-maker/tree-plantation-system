-- =======================================================
-- Tree Plantation and Monitoring System Database Schema
-- Database: tree_plantation_db
-- =======================================================

CREATE DATABASE IF NOT EXISTS `tree_plantation_db`
CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE `tree_plantation_db`;

-- Drop tables in proper referential order if re-creating
DROP TABLE IF EXISTS `maintenance_records`;
DROP TABLE IF EXISTS `monitoring_records`;
DROP TABLE IF EXISTS `plantation_events`;
DROP TABLE IF EXISTS `trees`;
DROP TABLE IF EXISTS `locations`;
DROP TABLE IF EXISTS `admins`;

-- 1. Admins Table
CREATE TABLE `admins` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `username` VARCHAR(50) NOT NULL UNIQUE,
    `password_hash` VARCHAR(255) NOT NULL,
    `full_name` VARCHAR(100) NOT NULL,
    `email` VARCHAR(100) NOT NULL UNIQUE,
    `role` VARCHAR(50) NOT NULL DEFAULT 'Administrator',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Locations Table
CREATE TABLE `locations` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `name` VARCHAR(150) NOT NULL,
    `city` VARCHAR(100) NOT NULL,
    `state` VARCHAR(100) NOT NULL,
    `country` VARCHAR(100) NOT NULL DEFAULT 'India',
    `latitude` DECIMAL(10, 7) NOT NULL,
    `longitude` DECIMAL(10, 7) NOT NULL,
    `area_sqm` DECIMAL(12, 2) DEFAULT 0.00,
    `description` TEXT,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Trees Table
CREATE TABLE `trees` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `tree_code` VARCHAR(50) NOT NULL UNIQUE,
    `name` VARCHAR(100) NOT NULL,
    `species` VARCHAR(100) NOT NULL,
    `plantation_date` DATE NOT NULL,
    `location_id` INT NOT NULL,
    `latitude` DECIMAL(10, 7) NOT NULL,
    `longitude` DECIMAL(10, 7) NOT NULL,
    `initial_height` DECIMAL(6, 2) NOT NULL COMMENT 'in meters',
    `current_height` DECIMAL(6, 2) NOT NULL COMMENT 'in meters',
    `health_status` ENUM('Healthy', 'Needs Attention', 'Critical', 'Dead') NOT NULL DEFAULT 'Healthy',
    `watering_frequency` VARCHAR(50) NOT NULL DEFAULT 'Twice a week',
    `description` TEXT,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT `fk_trees_location` FOREIGN KEY (`location_id`) REFERENCES `locations` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Plantation Events Table
CREATE TABLE `plantation_events` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `event_name` VARCHAR(150) NOT NULL,
    `event_date` DATE NOT NULL,
    `location_id` INT NULL,
    `trees_planted` INT NOT NULL DEFAULT 1,
    `organizer_name` VARCHAR(120) NOT NULL,
    `description` TEXT,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_events_location` FOREIGN KEY (`location_id`) REFERENCES `locations` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. Tree Monitoring Records Table
CREATE TABLE `monitoring_records` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `tree_id` INT NOT NULL,
    `inspection_date` DATE NOT NULL,
    `height` DECIMAL(6, 2) NOT NULL COMMENT 'in meters',
    `health_status` ENUM('Healthy', 'Needs Attention', 'Critical', 'Dead') NOT NULL,
    `growth_progress` VARCHAR(100) NOT NULL DEFAULT 'Normal',
    `watering_status` VARCHAR(50) NOT NULL DEFAULT 'Adequate',
    `disease_damage_notes` TEXT,
    `inspector_name` VARCHAR(100) NOT NULL,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_monitoring_tree` FOREIGN KEY (`tree_id`) REFERENCES `trees` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. Maintenance Records Table
CREATE TABLE `maintenance_records` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `tree_id` INT NOT NULL,
    `maintenance_date` DATE NOT NULL,
    `watering` TINYINT(1) NOT NULL DEFAULT 0,
    `fertilization` TINYINT(1) NOT NULL DEFAULT 0,
    `pruning` TINYINT(1) NOT NULL DEFAULT 0,
    `disease_treatment` TINYINT(1) NOT NULL DEFAULT 0,
    `notes` TEXT,
    `performed_by` VARCHAR(100) NOT NULL,
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_maintenance_tree` FOREIGN KEY (`tree_id`) REFERENCES `trees` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Indexes for performance on lookups & search
CREATE INDEX `idx_trees_status` ON `trees` (`health_status`);
CREATE INDEX `idx_trees_species` ON `trees` (`species`);
CREATE INDEX `idx_trees_location` ON `trees` (`location_id`);
CREATE INDEX `idx_monitoring_tree` ON `monitoring_records` (`tree_id`);
CREATE INDEX `idx_maintenance_tree` ON `maintenance_records` (`tree_id`);

-- =======================================================
-- Sample Data Insertion
-- Default admin credentials: username: admin / password: admin123
-- =======================================================

INSERT INTO `admins` (`id`, `username`, `password_hash`, `full_name`, `email`, `role`) VALUES
(1, 'admin', 'scrypt:32768:8:1$nHu5w7mixhX23qMa$2349855952d59f46a075f64a987bf2d3228d2258867c8842797010d2441e7b2cb461c7cf713c6a9ffd1fb67ccbe41a28c3f1a2bed3b06a207e84e5410b1f0db4', 'System Administrator', 'admin@treeplantation.org', 'Super Administrator');

-- Locations
INSERT INTO `locations` (`id`, `name`, `city`, `state`, `country`, `latitude`, `longitude`, `area_sqm`, `description`) VALUES
(1, 'Greenfield Eco Park', 'Bengaluru', 'Karnataka', 'India', 12.9715987, 77.5945627, 45000.00, 'Urban biodiversity park dedicated to native tree afforestation and bird nesting habitats.'),
(2, 'Riverside Forest Reserve', 'Mysuru', 'Karnataka', 'India', 12.2958104, 76.6393805, 120000.00, 'Riparian buffer zone plantation along the riverbanks to prevent soil erosion.'),
(3, 'Sunrise Community Woodland', 'Pune', 'Maharashtra', 'India', 18.5204303, 73.8567437, 32000.00, 'Community-managed peri-urban micro-forest supported by local volunteers and schools.'),
(4, 'Highland Hilltop Arboretum', 'Shimla', 'Himachal Pradesh', 'India', 31.1048294, 77.1734240, 28000.00, 'High-altitude botanical afforestation zone focused on Himalayan cedar and pine propagation.');

-- Plantation Events
INSERT INTO `plantation_events` (`id`, `event_name`, `event_date`, `location_id`, `trees_planted`, `organizer_name`, `description`) VALUES
(1, 'World Environment Day Mega Drive', '2026-06-05', 1, 150, 'Green Earth Initiative', 'Massive urban tree planting campaign engaging over 300 community volunteers and youth leaders.'),
(2, 'Monsoon Afforestation Campaign', '2026-07-15', 2, 220, 'Department of Forestry & Wildlife', 'Riverbank rehabilitation drive planting native soil-stabilizing species like bamboo, neem, and peepal.'),
(3, 'Corporate Green Future Drive', '2026-08-22', 3, 90, 'TechCorp Sustainability Team', 'CSR initiative focused on planting indigenous flowering and fruit-bearing trees.'),
(4, 'Autumn Canopy Restoration', '2026-10-10', 4, 110, 'Himalayan Conservation Guild', 'Planting cold-resilient deodar cedar and oak saplings along vulnerable eroded mountain ridges.');

-- Trees
INSERT INTO `trees` (`id`, `tree_code`, `name`, `species`, `plantation_date`, `location_id`, `latitude`, `longitude`, `initial_height`, `current_height`, `health_status`, `watering_frequency`, `description`) VALUES
(1, 'TREE-1001', 'Sacred Neem', 'Azadirachta indica', '2026-06-05', 1, 12.9716100, 77.5945800, 0.75, 2.10, 'Healthy', 'Twice a week', 'Vigorous native neem sapling planted during World Environment Day.'),
(2, 'TREE-1002', 'Grand Banyan', 'Ficus benghalensis', '2026-06-05', 1, 12.9716400, 77.5946100, 1.10, 2.80, 'Healthy', 'Weekly', 'Central shade canopy tree in Greenfield Park with aerial root development.'),
(3, 'TREE-1003', 'Royal Teak', 'Tectona grandis', '2026-07-15', 2, 12.2958300, 76.6394100, 0.90, 1.95, 'Healthy', 'Twice a week', 'High-quality timber species growing along the secondary perimeter.'),
(4, 'TREE-1004', 'Golden Gulmohar', 'Delonix regia', '2026-07-15', 2, 12.2958500, 76.6394300, 0.80, 1.45, 'Needs Attention', 'Daily', 'Shows slight leaf yellowing due to transient waterlogging after heavy rainfall.'),
(5, 'TREE-1005', 'Himalayan Deodar', 'Cedrus deodara', '2026-10-10', 4, 31.1048500, 77.1734500, 1.20, 1.55, 'Healthy', 'Weekly', 'Coniferous evergreen tree acclimated well to cold slope conditions.'),
(6, 'TREE-1006', 'Indian Peepal', 'Ficus religiosa', '2026-06-05', 1, 12.9716600, 77.5946300, 0.95, 2.45, 'Healthy', 'Twice a week', 'High oxygen-producing fig tree planted near the park meditation walkway.'),
(7, 'TREE-1007', 'Sweet Tamarind', 'Tamarindus indica', '2026-08-22', 3, 18.5204500, 73.8567600, 0.65, 1.10, 'Needs Attention', 'Daily', 'Under observation for minor aphid damage on tender shoots.'),
(8, 'TREE-1008', 'Purple Jacaranda', 'Jacaranda mimosifolia', '2026-08-22', 3, 18.5204700, 73.8567800, 0.85, 1.30, 'Critical', 'Daily', 'Stem collar partially damaged by heavy winds; reinforced with bamboo stakes.'),
(9, 'TREE-1009', 'Sandalwood Heritage', 'Santalum album', '2026-07-15', 2, 12.2958700, 76.6394500, 0.50, 0.95, 'Healthy', 'Twice a week', 'Protected hemi-parasitic aromatic wood tree with host plant planted alongside.'),
(10, 'TREE-1010', 'Silver Oak', 'Grevillea robusta', '2026-06-05', 1, 12.9716800, 77.5946500, 0.70, 0.70, 'Dead', 'None', 'Failed to establish due to subterranean termite infestation early in the season.');

-- Monitoring Records
INSERT INTO `monitoring_records` (`id`, `tree_id`, `inspection_date`, `height`, `health_status`, `growth_progress`, `watering_status`, `disease_damage_notes`, `inspector_name`) VALUES
(1, 1, '2026-07-05', 1.10, 'Healthy', 'Fast', 'Adequate', 'Fresh lush green foliage, active terminal bud development.', 'Dr. Ananya Sharma'),
(2, 1, '2026-09-10', 1.70, 'Healthy', 'Normal', 'Adequate', 'Strong vertical stem, no signs of foliar blight.', 'Rohan Deshmukh'),
(3, 1, '2026-11-15', 2.10, 'Healthy', 'Normal', 'Adequate', 'Excellent root collar health, canopy spreading steadily.', 'Dr. Ananya Sharma'),
(4, 4, '2026-09-20', 1.30, 'Healthy', 'Normal', 'Adequate', 'Initial seedling vigorous and responding well.', 'Pooja Nair'),
(5, 4, '2026-11-10', 1.45, 'Needs Attention', 'Slow', 'Overwatered', 'Lower leaflets showing mild chlorosis; drainage trench required.', 'Pooja Nair'),
(6, 7, '2026-10-01', 0.90, 'Healthy', 'Normal', 'Adequate', 'Tamarind sapling established well after transplant.', 'Vikram Patil'),
(7, 7, '2026-11-18', 1.10, 'Needs Attention', 'Slow', 'Adequate', 'Minor aphid infestation noted; recommended organic neem oil spray.', 'Vikram Patil'),
(8, 8, '2026-10-15', 1.15, 'Needs Attention', 'Slow', 'Dry', 'Foliage wilting due to wind stress.', 'Vikram Patil'),
(9, 8, '2026-11-20', 1.30, 'Critical', 'Stunted', 'Adequate', 'Wind damage near stem base; requires structural staking and biostimulant.', 'Vikram Patil'),
(10, 10, '2026-08-01', 0.70, 'Dead', 'No Growth', 'Dry', 'Sapling died from extensive root decay caused by subterranean termites.', 'Dr. Ananya Sharma');

-- Maintenance Records
INSERT INTO `maintenance_records` (`id`, `tree_id`, `maintenance_date`, `watering`, `fertilization`, `pruning`, `disease_treatment`, `notes`, `performed_by`) VALUES
(1, 1, '2026-06-12', 1, 1, 0, 0, 'Applied vermicompost mulch around tree basin and deep-watered.', 'Suresh Kumar'),
(2, 1, '2026-08-15', 1, 0, 1, 0, 'Pruned lateral suckers to promote single dominant stem leader.', 'Suresh Kumar'),
(3, 4, '2026-11-12', 0, 0, 0, 1, 'Excavated drainage channel to relieve waterlogged soil around root basin.', 'Kiran Verma'),
(4, 7, '2026-11-19', 1, 0, 0, 1, 'Sprayed 2% organic neem seed kernel oil extract to treat aphids.', 'Mahesh Joshi'),
(5, 8, '2026-11-21', 1, 1, 0, 1, 'Installed double-bamboo stabilizing stakes and applied amino acid booster.', 'Mahesh Joshi'),
(6, 2, '2026-07-20', 1, 1, 0, 0, 'Top-dressed with organic manure and watered thoroughly.', 'Suresh Kumar'),
(7, 3, '2026-09-05', 1, 0, 1, 0, 'Light pruning of low-lying branches and weeding within 1-meter radius.', 'Kiran Verma');
