-- INTEGRATION SUPPORT prepared by Member 6.
-- Member 4's current application selects client.full_name, while Member 2's
-- base table stores first_name and last_name. Apply once after member2/01_ddl.sql
-- on a clean database, before Member 4 runs the application.
USE ai_freelance_platform;

ALTER TABLE client
  ADD COLUMN full_name VARCHAR(101)
    GENERATED ALWAYS AS (CONCAT(first_name, ' ', last_name)) STORED;
