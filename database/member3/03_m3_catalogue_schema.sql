-- =====================================================================
-- 03_m3_catalogue_schema.sql
-- PUSL2019 Coursework C1 - AI Projects and Services Freelancing Platform
-- Module : AI Skills and Services Management (Member 3)
-- Tables : ai_category, ai_skill, ai_service,
--          freelancer_skill (junction), freelancer_service (junction)
-- Engine : MySQL 8.0.16+ / MariaDB 10.2+ (CHECK constraints are enforced)
-- Run after: the freelancer table (Member 1) exists.
-- =====================================================================

USE ai_freelance_platform;

-- ---------------------------------------------------------------------
-- 1. ai_category
-- Stores each AI area once (Machine Learning, NLP, ...). Skills and
-- services point here by category_id, so a category name is never
-- repeated in other tables (this is what keeps the design in 3NF).
-- ---------------------------------------------------------------------
CREATE TABLE ai_category (
    category_id    INT          NOT NULL AUTO_INCREMENT,
    category_name  VARCHAR(60)  NOT NULL,
    description    VARCHAR(255) NULL,
    is_active      TINYINT(1)   NOT NULL DEFAULT 1,
    CONSTRAINT pk_ai_category       PRIMARY KEY (category_id),
    CONSTRAINT uq_ai_category_name  UNIQUE (category_name),
    CONSTRAINT chk_ai_category_name CHECK (CHAR_LENGTH(TRIM(category_name)) > 0),
    CONSTRAINT chk_ai_category_act  CHECK (is_active IN (0,1))
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 2. ai_skill
-- A capability a freelancer can HAVE and a project can REQUIRE.
-- Each skill belongs to exactly one category (1:N from ai_category).
-- ON DELETE RESTRICT: a category that still has skills cannot be deleted.
-- ---------------------------------------------------------------------
CREATE TABLE ai_skill (
    skill_id     INT          NOT NULL AUTO_INCREMENT,
    skill_name   VARCHAR(80)  NOT NULL,
    category_id  INT          NOT NULL,
    description  VARCHAR(255) NULL,
    is_active    TINYINT(1)   NOT NULL DEFAULT 1,
    created_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT pk_ai_skill       PRIMARY KEY (skill_id),
    CONSTRAINT uq_ai_skill_name  UNIQUE (skill_name),
    CONSTRAINT fk_ai_skill_category FOREIGN KEY (category_id)
        REFERENCES ai_category (category_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT chk_ai_skill_name CHECK (CHAR_LENGTH(TRIM(skill_name)) > 0),
    CONSTRAINT chk_ai_skill_act  CHECK (is_active IN (0,1))
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 3. ai_service
-- A sellable AI service a freelancer can OFFER (e.g. chatbot development).
-- standard_rate is a guide price in LKR; freelancers set their own rate
-- in freelancer_service.custom_rate.
-- ---------------------------------------------------------------------
CREATE TABLE ai_service (
    service_id     INT           NOT NULL AUTO_INCREMENT,
    service_name   VARCHAR(100)  NOT NULL,
    category_id    INT           NOT NULL,
    description    VARCHAR(255)  NULL,
    standard_rate  DECIMAL(10,2) NULL,
    is_active      TINYINT(1)    NOT NULL DEFAULT 1,
    created_at     DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT pk_ai_service       PRIMARY KEY (service_id),
    CONSTRAINT uq_ai_service_name  UNIQUE (service_name),
    CONSTRAINT fk_ai_service_category FOREIGN KEY (category_id)
        REFERENCES ai_category (category_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT chk_ai_service_name CHECK (CHAR_LENGTH(TRIM(service_name)) > 0),
    CONSTRAINT chk_ai_service_rate CHECK (standard_rate IS NULL OR standard_rate >= 0),
    CONSTRAINT chk_ai_service_act  CHECK (is_active IN (0,1))
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 4. freelancer_skill  (junction: freelancer M:N ai_skill)
-- Composite PK (freelancer_id, skill_id) means the same freelancer can
-- add the same skill only once (requirement M3-FR6).
-- proficiency_level and years_experience depend on BOTH keys, so they
-- belong here and not in freelancer or ai_skill (2NF).
-- Delete rules:
--   freelancer deleted -> their skill rows go too (CASCADE)
--   skill in use       -> cannot be deleted (RESTRICT); admin deactivates it
-- ---------------------------------------------------------------------
CREATE TABLE freelancer_skill (
    freelancer_id      INT         NOT NULL,
    skill_id           INT         NOT NULL,
    proficiency_level  VARCHAR(20) NOT NULL DEFAULT 'Beginner',
    years_experience   INT         NOT NULL DEFAULT 0,
    added_at           DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT pk_freelancer_skill PRIMARY KEY (freelancer_id, skill_id),
    CONSTRAINT fk_fs_freelancer FOREIGN KEY (freelancer_id)
        REFERENCES freelancer (freelancer_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_fs_skill FOREIGN KEY (skill_id)
        REFERENCES ai_skill (skill_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT chk_fs_proficiency CHECK (proficiency_level IN ('Beginner','Intermediate','Advanced','Expert')),
    CONSTRAINT chk_fs_years       CHECK (years_experience BETWEEN 0 AND 50)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 5. freelancer_service  (junction: freelancer M:N ai_service)
-- custom_rate = the freelancer's own price (LKR) for this service.
-- delivery_days = how many days they need to deliver it.
-- ---------------------------------------------------------------------
CREATE TABLE freelancer_service (
    freelancer_id  INT           NOT NULL,
    service_id     INT           NOT NULL,
    custom_rate    DECIMAL(10,2) NOT NULL,
    delivery_days  INT           NOT NULL,
    added_at       DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT pk_freelancer_service PRIMARY KEY (freelancer_id, service_id),
    CONSTRAINT fk_fsv_freelancer FOREIGN KEY (freelancer_id)
        REFERENCES freelancer (freelancer_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_fsv_service FOREIGN KEY (service_id)
        REFERENCES ai_service (service_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT chk_fsv_rate CHECK (custom_rate >= 0),
    CONSTRAINT chk_fsv_days CHECK (delivery_days BETWEEN 1 AND 365)
) ENGINE=InnoDB;

-- Note on indexes: InnoDB automatically creates an index for every
-- foreign key column that is not already the first column of an index
-- (e.g. freelancer_skill.skill_id, ai_skill.category_id). So searches
-- like "which freelancers have skill X" are already indexed and no extra
-- CREATE INDEX statements are needed. SHOW INDEX FROM freelancer_skill;
-- proves this.
