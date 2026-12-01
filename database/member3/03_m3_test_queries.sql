-- =====================================================================
-- 03_m3_test_queries.sql
-- Report queries for the AI Skills and Services module (Member 3).
-- Run each query and screenshot the output for the report.
-- =====================================================================

USE ai_freelance_platform;

-- Q1. Row counts (proves 10+ rows in every table)
SELECT 'ai_category' AS table_name, COUNT(*) AS row_count FROM ai_category
UNION ALL SELECT 'ai_skill',           COUNT(*) FROM ai_skill
UNION ALL SELECT 'ai_service',         COUNT(*) FROM ai_service
UNION ALL SELECT 'freelancer_skill',   COUNT(*) FROM freelancer_skill
UNION ALL SELECT 'freelancer_service', COUNT(*) FROM freelancer_service;

-- Q2. Skills per freelancer (freelancers with their skills)
SELECT f.freelancer_id, f.full_name, s.skill_name, c.category_name,
       fs.proficiency_level, fs.years_experience
  FROM freelancer f
  JOIN freelancer_skill fs ON fs.freelancer_id = f.freelancer_id
  JOIN ai_skill s          ON s.skill_id       = fs.skill_id
  JOIN ai_category c       ON c.category_id    = s.category_id
 ORDER BY f.freelancer_id, s.skill_name;

-- Q3. Freelancers per skill (how many freelancers have each skill)
SELECT s.skill_id, s.skill_name, COUNT(fs.freelancer_id) AS freelancer_count
  FROM ai_skill s
  LEFT JOIN freelancer_skill fs ON fs.skill_id = s.skill_id
 GROUP BY s.skill_id, s.skill_name
 ORDER BY freelancer_count DESC, s.skill_name;

-- Q4. Services by category
SELECT c.category_name, sv.service_name, sv.standard_rate,
       CASE sv.is_active WHEN 1 THEN 'Active' ELSE 'Inactive' END AS status
  FROM ai_category c
  JOIN ai_service sv ON sv.category_id = c.category_id
 ORDER BY c.category_name, sv.service_name;

-- Q5. Catalogue size per category (LEFT JOIN so empty categories show 0)
SELECT c.category_name,
       (SELECT COUNT(*) FROM ai_skill   s  WHERE s.category_id  = c.category_id) AS skills,
       (SELECT COUNT(*) FROM ai_service sv WHERE sv.category_id = c.category_id) AS services
  FROM ai_category c
 ORDER BY c.category_id;

-- Q6. Freelancers having ALL of a set of skills (here: skills 1 AND 2)
--     A freelancer qualifies when the number of matching rows equals the
--     number of skills asked for.
SELECT f.freelancer_id, f.full_name
  FROM freelancer f
  JOIN freelancer_skill fs ON fs.freelancer_id = f.freelancer_id
 WHERE fs.skill_id IN (1, 2)
 GROUP BY f.freelancer_id, f.full_name
HAVING COUNT(DISTINCT fs.skill_id) = 2;

-- Q7. Services each freelancer offers, with their price vs the guide price
SELECT f.full_name, sv.service_name, sv.standard_rate, fsv.custom_rate,
       fsv.custom_rate - sv.standard_rate AS difference_from_guide,
       fsv.delivery_days
  FROM freelancer_service fsv
  JOIN freelancer f  ON f.freelancer_id = fsv.freelancer_id
  JOIN ai_service sv ON sv.service_id   = fsv.service_id
 ORDER BY f.full_name, sv.service_name;

-- Q8. Most offered services (useful for Member 6's reports)
SELECT sv.service_name, COUNT(fsv.freelancer_id) AS offered_by,
       ROUND(AVG(fsv.custom_rate), 2) AS avg_rate
  FROM ai_service sv
  LEFT JOIN freelancer_service fsv ON fsv.service_id = sv.service_id
 GROUP BY sv.service_id, sv.service_name
 ORDER BY offered_by DESC, sv.service_name;

-- Q9. Show the keys and constraints that were created
SELECT TABLE_NAME, CONSTRAINT_NAME, CONSTRAINT_TYPE
  FROM information_schema.TABLE_CONSTRAINTS
 WHERE TABLE_SCHEMA = 'ai_freelance_platform'
   AND TABLE_NAME IN ('ai_category','ai_skill','ai_service','freelancer_skill','freelancer_service')
 ORDER BY TABLE_NAME, CONSTRAINT_TYPE, CONSTRAINT_NAME;
