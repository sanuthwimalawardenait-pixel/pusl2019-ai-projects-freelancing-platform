# Member 4 - Project, Requirements, Proposals and Assignments (database)

Database: `ai_freelance_platform` (shared group database).

## Tables owned
`Project`, `Project_Requirement`, `Proposal`, `Project_Assignment`

## SQL objects
- Trigger 1 `trg_project_status_on_assignment` (03): after an assignment is inserted, the project becomes Assigned, the chosen proposal Accepted and other Pending proposals Rejected.
- Stored Procedure 1 `sp_create_project` (02): validates the client, title, description, budget and deadline, then creates an Open project.
- Guard triggers (04): block proposals on non-Open projects or by non-Active freelancers, block invalid project status changes, and require an assignment's proposal to match the same project and freelancer.

## Run order
1. Run the other members' scripts first (they own `client`, `freelancer`, `ai_skill`, `ai_service`).
2. Run `01_ddl.sql`, `02_stored_procedure1.sql`, `03_trigger1.sql`, `04_guard_triggers.sql`, then `05_sample_data.sql`.
3. Optionally run `07_assignment_guard_test.sql` after `05` — optional integration data for Member 5's review tests. It checks that an assignment cannot point to a proposal for a different freelancer,     uses a transaction, and rolls back its test data.
4. `06_tests.sql` contains additional tests and changes data; use a fresh database for clean screenshots.

## Dependencies on other members
- Foreign keys: `client(client_id)`, `freelancer(freelancer_id)`, `ai_skill(skill_id)`, `ai_service(service_id)` (lower-case names, matching Member 3).
- `Project_Assignment.payment_progress_status` ENUM('Unpaid','Partially Paid','Paid') DEFAULT 'Unpaid' is used by Member 5's payment trigger.
- `05_sample_data.sql` assumes client IDs 1-4 and freelancer IDs 1-6 exist (client 4 and freelancer 6 are Suspended), plus the referenced `ai_skill` and `ai_service` rows.

## test_only/
`00_member4_mock_prerequisites_TEST_ONLY.sql` creates stand-in tables and rows so this module can be tested alone. Do NOT run it in the integrated database.
