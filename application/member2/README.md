# Member 2: Client and Organization Management

Stores clients and their organizations, with registration, login, profile editing, organization details and a project dashboard.

## Database (`database/member2/`, database `ai_freelance_platform`, MySQL 8.0)
`database/full_install.sql` loads these in order:
1. `01_ddl.sql`: `organization` and `client` tables
2. `02_sample_data.sql`: 10 organizations, 10 clients
3. `03_test_accounts.sql`: password hashes for sample clients (made by `make_test_accounts.py`)
4. `04_enforce_client_type_rule.sql`: client type rule

## Application (`application/member2/`)
Python (Flask). In the group app it is served at `/clients/`. Database settings are read from `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD` and `DB_NAME`.

## Test login
Email: `amara.perera@nexora-ai.example`
Password (shared by sample clients): `Test@1234`
Only Active clients can post projects.

## Evidence
Screenshots are in `database/member2/evidence/`, listed in `file_list.txt`.
