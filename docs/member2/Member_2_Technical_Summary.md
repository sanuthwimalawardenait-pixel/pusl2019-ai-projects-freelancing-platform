# Member 2 Technical Summary (DRAFT): Client and Organization Management

PUSL2019 Coursework C1 | AI Projects and Services Freelancing Platform
Member: Pavindu Minsara | Database: `ai_freelance_platform` (MySQL 8.0)

> DRAFT NOTE (delete before sending): Sections 1 to 9 are drafted from the agreed table design. Read every line, fix anything that does not match what you really built, and be ready to explain it. Sections 10 to 15 must be filled in from real results.

---

## 1. Module introduction

The Client and Organization module creates the demand side of the platform. It stores clients (people who post AI projects) and the organizations they may belong to. It provides registration, login, profile editing, organization details and a client dashboard listing the projects a client has posted. Its `client_id` is the owner key used by Member 4's `Project` table.

## 2. Features implemented

> Only keep the lines you have actually built and tested.

- Client registration (individual, or linked to an organization); duplicate emails are rejected.
- Login and logout with bcrypt-hashed passwords and sessions.
- Client profile viewing and editing (name, phone, country).
- Organization creation and editing, linked to the client.
- Client dashboard with a "My Projects" table (title, budget, status) read from Member 4's `Project` table.
- Link from the dashboard into Member 4's project-posting page; non-Active clients are blocked.
- Input validation and friendly database error messages (duplicate email, invalid organization, invalid value).

## 3. Entities and tables created

- `organization`
- `client`

## 4. Attributes, data types and constraints

**organization**

| Column | Type | Constraints |
|---|---|---|
| organization_id | INT | PRIMARY KEY, AUTO_INCREMENT |
| organization_name | VARCHAR(100) | NOT NULL, UNIQUE |
| industry | VARCHAR(60) | optional |
| website | VARCHAR(150) | optional |
| country | VARCHAR(100) | optional |
| contact_email | VARCHAR(100) | optional; CHECK (NULL or matches an email pattern) |
| registration_date | DATE | NOT NULL, DEFAULT current date |

**client**

| Column | Type | Constraints |
|---|---|---|
| client_id | INT | PRIMARY KEY, AUTO_INCREMENT |
| first_name | VARCHAR(50) | NOT NULL |
| last_name | VARCHAR(50) | NOT NULL |
| email | VARCHAR(100) | NOT NULL, UNIQUE |
| password_hash | VARCHAR(255) | NOT NULL (bcrypt hash, never plain text) |
| phone | VARCHAR(20) | optional |
| country | VARCHAR(100) | optional |
| client_type | VARCHAR(20) | NOT NULL, CHECK in ('Individual','Organization') |
| organization_id | INT | NULL allowed, FOREIGN KEY to organization(organization_id) |
| registration_date | DATE | NOT NULL, DEFAULT current date |
| account_status | VARCHAR(20) | NOT NULL, DEFAULT 'Active', CHECK in ('Active','Suspended','Inactive') |

## 5. Relationships and foreign keys

| Relationship | Cardinality | Implementation |
|---|---|---|
| Organization to Client | 1:N; a client's membership is optional | `client.organization_id`, nullable foreign key |
| Client to Project | 1:N; a client may have zero or many projects | `Project.client_id` NOT NULL foreign key to `client(client_id)` (table owned by Member 4) |

## 6. Assumptions

- A client belongs to at most one organization; an organization can have many clients (for example staff of one company).
- An individual client has no organization, so `organization_id` is NULL.
- `client_type` is set from whether the client is linked to an organization. (See section 8 for why this is a deliberate redundancy.)
- Account status values are Active, Suspended and Inactive, agreed with the other members. A non-Active client cannot post a project.
- Sample accounts use one shared test password (documented in the README) so login can be tested; real registrations use their own hashed passwords.

## 7. Relational mapping

1. Entity **Organization** becomes table `organization` with primary key `organization_id`; its attributes become columns.
2. Entity **Client** becomes table `client` with primary key `client_id`; its attributes become columns.
3. The relationship **Organization 1:N Client** is mapped by placing the primary key of the "one" side as a foreign key on the "many" side: `client.organization_id` references `organization.organization_id`.
4. Participation: a client does not have to belong to an organization, so the foreign key allows NULL (optional participation). An organization may exist with no clients.
5. The relationship **Client 1:N Project** is mapped by Member 4's `Project.client_id` foreign key (NOT NULL, because every project must have an owner).
6. My part of the ERD has no many-to-many relationship (no junction table), no 1:1 relationship and no weak entity, so none of those steps apply.

## 8. Normalization up to 3NF

**Unnormalised (first draft).** One table holding everything:

`ClientOrg(client_id, first_name, last_name, email, password_hash, phone, country, client_type, account_status, organization_name, industry, website, org_country, contact_email, org_registration_date)`

Problem: if five staff belong to one company, the company's name, industry, website and contact details are repeated in five rows. Changing the website means editing five rows (update anomaly), and an organization cannot be stored before it has a client (insertion anomaly).

**1NF.** Every column holds a single atomic value (no lists or repeating groups) and the table has a primary key (`client_id`). The draft already satisfies 1NF.

**2NF.** A table is in 2NF if it is in 1NF and no non-key column depends on only part of a composite key. Both tables use a single-column primary key, so partial dependencies cannot occur.

**3NF.** A table is in 3NF if it is in 2NF and no non-key column depends on another non-key column. In the first draft, `industry`, `website`, `org_country` and `contact_email` depend on `organization_name`, which depends on `client_id` (a transitive dependency). I removed it by moving the organization attributes into their own table, `organization`, and linking it from `client` with `organization_id`. Now each fact about an organization is stored once, and every non-key column in `client` depends only on `client_id`.

Final tables: `organization` (key `organization_id`) and `client` (key `client_id`, candidate key `email`). Both are in 3NF.

**Deliberate redundancy.** `client_type` can be worked out from whether `organization_id` is NULL. I kept it because the agreed design includes it and it makes filtering and reporting simpler. The application sets it consistently when a client registers or creates an organization. The database CHECK only restricts the allowed values; it does not force `client_type` to match `organization_id`.

## 9. Data dictionary

> Field-by-field descriptions. Section 4 lists types and constraints; this adds the meaning of each field.

**organization**

| Field | Type | Constraints | Description |
|---|---|---|---|
| organization_id | INT | PK, auto-increment | Unique ID for each organization |
| organization_name | VARCHAR(100) | NOT NULL, UNIQUE | Official name of the company or institution |
| industry | VARCHAR(60) | optional | Business sector, for example Healthcare |
| website | VARCHAR(150) | optional | Organization's web address |
| country | VARCHAR(100) | optional | Country where the organization is based |
| contact_email | VARCHAR(100) | optional, email-format CHECK | Main contact address of the organization |
| registration_date | DATE | NOT NULL, default today | Date the organization was added |

**client**

| Field | Type | Constraints | Description |
|---|---|---|---|
| client_id | INT | PK, auto-increment | Unique ID for each client; used as owner key in Project |
| first_name | VARCHAR(50) | NOT NULL | Client's first name |
| last_name | VARCHAR(50) | NOT NULL | Client's last name |
| email | VARCHAR(100) | NOT NULL, UNIQUE | Login email; no two clients can share one |
| password_hash | VARCHAR(255) | NOT NULL | bcrypt hash of the password |
| phone | VARCHAR(20) | optional | Contact phone number |
| country | VARCHAR(100) | optional | Client's country |
| client_type | VARCHAR(20) | NOT NULL, CHECK | 'Individual' or 'Organization' |
| organization_id | INT | FK, nullable | Organization the client belongs to; NULL for individuals |
| registration_date | DATE | NOT NULL, default today | Date the client registered |
| account_status | VARCHAR(20) | NOT NULL, default 'Active', CHECK | 'Active', 'Suspended' or 'Inactive'; managed by the admin |

## 10. SQL code and screenshots

> TO FILL: list the SQL files (`database/member2/01_ddl.sql`, `02_sample_data.sql`, `03_test_accounts.sql`) and the screenshot file names from `file_list.txt` that actually exist.

## 11. Sample data screenshots

> TO FILL: `M2_Fig05_Organization_data.png` and `M2_Fig06_Client_data.png` (10 rows each), taken from `ai_freelance_platform`.

## 12. UI screenshots

> TO FILL: registration, login, profile, organization form and dashboard. Only include screenshots that exist.

## 13. Test cases and actual results

> TO FILL: copy the table below and record exactly what you saw. Never write a result you did not observe.

| ID | Scenario | Input | Expected | Actual result |
|---|---|---|---|---|
| M2-T1 | Register individual client | Valid data, no organization | Row created with NULL organization_id | |
| M2-T2 | Register organization client | Existing organization | Client linked correctly | |
| M2-T3 | Duplicate email | Existing email | Rejected | |
| M2-T4 | Invalid organization | organization_id not in table | Rejected by foreign key | |
| M2-T5 | Edit client profile | Change phone and country | Database updated | |
| M2-T6 | Client with many projects | Client owning 3 projects | Dashboard lists all 3 with correct status | |
| M2-T7 | Suspended client posts project | Status Suspended | Blocked | |
| M2-T8 | Invalid client_type | Value "Other" | Rejected by CHECK | |

## 14. Individual contribution

> TO FILL: list your commits (dates and messages) from the GitHub history, and the files you authored: `database/member2/*`, the application files, and the evidence folder.

## 15. Relevant references and AI use

> TO FILL AND CONFIRM: only write what is true.

- AI tool used: Claude (Anthropic), 5 December 2026. Used for: reviewing and drafting the SQL table design and sample data, drafting the Flask application routes and page templates, a script to generate bcrypt test hashes, and drafting documentation sections (normalization, mapping, data dictionary).
- I ran, tested and checked the SQL and application myself on the shared database, and I understand the code I am submitting.
- Other sources: [add any websites or tutorials you used, for example Flask, bcrypt and MySQL documentation].
