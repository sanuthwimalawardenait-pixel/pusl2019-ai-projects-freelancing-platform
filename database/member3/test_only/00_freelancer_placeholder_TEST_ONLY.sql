-- #####################################################################
-- ##  TEST-ONLY FILE - NOT PART OF THE FINAL DATABASE                 ##
-- ##  Do NOT include this in the integrated group script.             ##
-- ##  It only exists so Member 3's tables can be tested before        ##
-- ##  Member 1's real freelancer table is merged. Replace it with     ##
-- ##  Member 1's script and delete this file at integration.          ##
-- #####################################################################
-- =====================================================================
-- 00_freelancer_placeholder_TEST_ONLY.sql
-- PUSL2019 Coursework C1 - AI Projects and Services Freelancing Platform
--
-- TEMPORARY PLACEHOLDER - OWNED BY MEMBER 1 (Freelancer Management)
-- Member 3's junction tables need a freelancer table to reference.
-- Until Member 1's real script is merged, this minimal version lets the
-- catalogue module be built and tested. When Member 1's
-- 01_freelancer_schema.sql is ready, DELETE THIS FILE and run theirs
-- instead. Only freelancer_id (INT) is relied on by Member 3.
-- =====================================================================

CREATE DATABASE IF NOT EXISTS ai_freelance_platform
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE ai_freelance_platform;

CREATE TABLE IF NOT EXISTS freelancer (
    freelancer_id   INT          NOT NULL AUTO_INCREMENT,
    full_name       VARCHAR(100) NOT NULL,
    email           VARCHAR(120) NOT NULL,
    account_status  VARCHAR(20)  NOT NULL DEFAULT 'Active',
    CONSTRAINT pk_freelancer PRIMARY KEY (freelancer_id),
    CONSTRAINT uq_freelancer_email UNIQUE (email),
    CONSTRAINT chk_freelancer_status CHECK (account_status IN ('Active','Suspended','Inactive'))
) ENGINE=InnoDB;

INSERT INTO freelancer (freelancer_id, full_name, email, account_status) VALUES
 (1,  'Nimal Perera',        'nimal.perera@example.lk',      'Active'),
 (2,  'Sanduni Jayawardena', 'sanduni.j@example.lk',         'Active'),
 (3,  'Kasun Fernando',      'kasun.fernando@example.lk',    'Active'),
 (4,  'Tharushi Silva',      'tharushi.silva@example.lk',    'Active'),
 (5,  'Ravindu Bandara',     'ravindu.b@example.lk',         'Active'),
 (6,  'Ishara Wickramasinghe','ishara.w@example.lk',         'Active'),
 (7,  'Dilan Rathnayake',    'dilan.r@example.lk',           'Active'),
 (8,  'Hiruni Gunasekara',   'hiruni.g@example.lk',          'Active'),
 (9,  'Amaya Senanayake',    'amaya.s@example.lk',           'Suspended'),
 (10, 'Pasindu Herath',      'pasindu.h@example.lk',         'Active'),
 (11, 'Chathuri Dissanayake','chathuri.d@example.lk',        'Active'),
 (12, 'Yasiru Karunaratne',  'yasiru.k@example.lk',          'Inactive');
