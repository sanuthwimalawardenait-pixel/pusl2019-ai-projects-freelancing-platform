# Member 6 Admin table design

## Design status

The Admin table DDL and Flask administration/reporting screens are prepared for MySQL/MariaDB because the available Member 2–5 SQL uses that dialect. Member 1's database script remains a MySQL review draft based on the SQL Server version, so the group still needs to approve one shared engine and run the module on the integrated database. The Member 6 SQL and app are not yet combined-database tested.

## Data dictionary

| Field | Type | Constraints | Meaning |
|---|---|---|---|
| `admin_id` | `INT` | Primary key, auto-increment, not null | Unique identifier for each administrator. |
| `full_name` | `VARCHAR(100)` | Not null; trimmed value must not be blank | Administrator's display name. |
| `email` | `VARCHAR(100)` | Not null, unique; trimmed value must not be blank | Sign-in/contact email. Uniqueness follows the database collation; the application should normalize email consistently. |
| `password_hash` | `VARCHAR(255)` | Not null | Salted password hash produced and verified by the application. Plain-text passwords must not be stored. |
| `admin_role` | `VARCHAR(30)` | Not null; defaults to `Platform Admin`; constrained to `Platform Admin`, `Support`, or `Finance` | Administrator's responsibility within the platform. These role values are proposed for this design. |
| `created_date` | `DATE` | Not null; defaults to the current date | Date the administrator account was created. |
| `account_status` | `VARCHAR(20)` | Not null; defaults to `Active`; constrained to `Active`, `Suspended`, or `Inactive` | Whether the administrator account may be used. |

## Relational mapping

`Admin` is a strong entity, so it maps to its own table. `admin_id` is the auto-generated primary key. `email` is an alternate candidate key enforced by a unique constraint. The remaining attributes are stored on the administrator row because each describes one administrator and depends on that administrator's key. No foreign key is needed for the current scope. If the group later implements complaints, `Complaint.handled_by` may reference `admin.admin_id`; the optional Complaint table is not included now.

## Normalization to 3NF

The table stores one administrator per row, with atomic values and no repeating groups (1NF). Its primary key is a single column, so there can be no partial dependency on part of a composite key (2NF). Each non-key field describes the administrator identified by `admin_id`; no non-key field stores another field's descriptive details or determines additional non-key attributes (3NF). `email` is also unique, so it is an alternate key. Role and status are constrained values; no separate role or status descriptions are stored here that would create a transitive dependency.

## Assumptions and implementation notes

- Complaints/disputes are omitted unless the group implements them.
- Email-format validation and password hashing/verification are handled by the application layer.
- No sample administrator account is inserted by the schema file. Use `application/member6/create_admin.py` to create an account with an application-generated password hash.
- The DDL's database dialect, table-name casing, and account status list must be confirmed against the approved group schema.

## AI assistance note

This initial design text and SQL draft were prepared with AI assistance. Member 6 should review, understand, and accurately disclose that assistance in the group's required AI-use declaration.
