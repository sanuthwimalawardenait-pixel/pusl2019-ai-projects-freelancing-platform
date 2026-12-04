-- =====================================================================
-- 03_m3_procedure_optional.sql
-- OPTIONAL extra stored procedure (Member 3) - agree with the group first.
-- The brief lists "retrieve freelancers based on required skills" as an
-- example stored procedure. The required minimum (SP1 by Member 4, SP2
-- by Member 6) is already covered; this one is an extra.
--
-- sp_find_freelancers_by_skill(skill_id, minimum_level)
--   Returns ACTIVE freelancers who have the given skill at the given
--   proficiency level or higher, best first.
--   Validates: skill exists, skill is active, level is a valid value.
-- =====================================================================

USE ai_freelance_platform;

DROP PROCEDURE IF EXISTS sp_find_freelancers_by_skill;

DELIMITER $$

CREATE PROCEDURE sp_find_freelancers_by_skill (
    IN p_skill_id  INT,
    IN p_min_level VARCHAR(20)
)
BEGIN
    DECLARE v_skill_count INT DEFAULT 0;
    DECLARE v_active      TINYINT DEFAULT 0;
    DECLARE v_min_rank    INT DEFAULT 0;

    -- 1. Turn the level text into a number so levels can be compared
    --    (Beginner=1 ... Expert=4). FIELD() returns 0 if not in the list.
    SET v_min_rank = FIELD(p_min_level, 'Beginner','Intermediate','Advanced','Expert');

    IF v_min_rank = 0 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Invalid level. Use Beginner, Intermediate, Advanced or Expert.';
    END IF;

    -- 2. Check the skill exists and is active
    SELECT COUNT(*), COALESCE(MAX(is_active), 0)
      INTO v_skill_count, v_active
      FROM ai_skill
     WHERE skill_id = p_skill_id;

    IF v_skill_count = 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Skill not found.';
    END IF;

    IF v_active = 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Skill is inactive.';
    END IF;

    -- 3. Return matching freelancers, highest level and experience first
    SELECT f.freelancer_id,
           f.full_name,
           s.skill_name,
           c.category_name,
           fs.proficiency_level,
           fs.years_experience
      FROM freelancer_skill fs
      JOIN freelancer  f ON f.freelancer_id = fs.freelancer_id
      JOIN ai_skill    s ON s.skill_id      = fs.skill_id
      JOIN ai_category c ON c.category_id   = s.category_id
     WHERE fs.skill_id = p_skill_id
       AND f.account_status = 'Active'
       AND FIELD(fs.proficiency_level, 'Beginner','Intermediate','Advanced','Expert') >= v_min_rank
     ORDER BY FIELD(fs.proficiency_level, 'Beginner','Intermediate','Advanced','Expert') DESC,
              fs.years_experience DESC;
END$$

DELIMITER ;

-- Tests (run one at a time and screenshot each):
-- CALL sp_find_freelancers_by_skill(1, 'Intermediate');  -- normal: 3 freelancers (1, 7, 4)
-- CALL sp_find_freelancers_by_skill(1, 'Expert');        -- boundary: only freelancer 1
-- CALL sp_find_freelancers_by_skill(1, 'Beginner');      -- boundary: freelancer 12 is Inactive, so still 3
-- CALL sp_find_freelancers_by_skill(999, 'Beginner');    -- invalid: 'Skill not found.'
-- CALL sp_find_freelancers_by_skill(20, 'Beginner');     -- invalid: 'Skill is inactive.'
-- CALL sp_find_freelancers_by_skill(1, 'Master');        -- invalid: 'Invalid level...'
