-- Member 6 integration setup.
-- Creates the shared project database without deleting an existing database.
-- Run this once on the MySQL/MariaDB server everyone will use.
CREATE DATABASE IF NOT EXISTS ai_freelance_platform
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE ai_freelance_platform;
