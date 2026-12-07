-- Member 2: enforce the client / organization rule in the database.
-- An 'Individual' client must have no organization (organization_id IS NULL).
-- An 'Organization' client must be linked to an organization (organization_id IS NOT NULL).
-- Run this after 01_ddl.sql, 02_sample_data.sql and 03_test_accounts.sql.
-- Generated with Claude (Anthropic) on 6 December 2026 and adapted by Pavindu.

USE ai_freelance_platform;

ALTER TABLE client
  ADD CONSTRAINT chk_client_type_org CHECK (
    (client_type = 'Individual'   AND organization_id IS NULL) OR
    (client_type = 'Organization' AND organization_id IS NOT NULL)
  );
