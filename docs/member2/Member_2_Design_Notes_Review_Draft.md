# Member 2 design notes — review draft

**Prepared by Sanuth (Member 6) as integration support on 6 December 2026.**  
**Status: draft for Pavindu (Member 2) to review, correct, and adopt.** This records the schema currently committed in `database/member2/01_ddl.sql`; it is not evidence that the SQL or application has been run successfully.

## 1. Data dictionary

### `organization`

| Field | SQL type | Constraints in current DDL | Meaning |
|---|---|---|---|
| `organization_id` | INT | Primary key; auto increment | Unique organization identifier. |
| `organization_name` | VARCHAR(100) | NOT NULL; UNIQUE | Organization's display name. |
| `industry` | VARCHAR(60) | Nullable | Industry or business area. |
| `website` | VARCHAR(150) | Nullable | Organization website. |
| `country` | VARCHAR(100) | Nullable | Organization's country. |
| `contact_email` | VARCHAR(100) | Nullable; CHECK accepts NULL or a simple email-shaped string | General contact email. |
| `registration_date` | DATE | NOT NULL; defaults to CURRENT_DATE | Date the organization record was created. |

### `client`

| Field | SQL type | Constraints in current DDL | Meaning |
|---|---|---|---|
| `client_id` | INT | Primary key; auto increment | Unique client identifier; Member 4 uses it as project owner. |
| `first_name` | VARCHAR(50) | NOT NULL | Client's given name. |
| `last_name` | VARCHAR(50) | NOT NULL | Client's family name. |
| `email` | VARCHAR(100) | NOT NULL; UNIQUE | Client sign-in/contact email. |
| `password_hash` | VARCHAR(255) | NOT NULL | Salted password hash; never store a plain-text password. |
| `phone` | VARCHAR(20) | Nullable | Client phone number. |
| `country` | VARCHAR(100) | Nullable | Client's country. |
| `client_type` | VARCHAR(20) | NOT NULL; CHECK in `Individual`, `Organization` | Declares whether the client acts individually or for an organization. |
| `organization_id` | INT | Nullable; FK to `organization.organization_id` | Organization the client is linked to, when applicable. |
| `registration_date` | DATE | NOT NULL; defaults to CURRENT_DATE | Date the client record was created. |
| `account_status` | VARCHAR(20) | NOT NULL; defaults to `Active`; CHECK in `Active`, `Suspended`, `Inactive` | Account state used by the platform and admin module. |

The current table definitions are in [database/member2/01_ddl.sql](../../database/member2/01_ddl.sql). The names and constraints above mirror that file.

## 2. Relational mapping

1. Map the `Organization` entity to `organization`. Its identifier becomes `organization_id`, the primary key.
2. Map the `Client` entity to `client`. Its identifier becomes `client_id`, the primary key.
3. The intended Organization-to-Client relationship is one-to-many: one organization may be associated with several client users; each client may be associated with zero or one organization. Implement the relationship with nullable `client.organization_id` referencing `organization.organization_id`.
4. A client's projects are owned through `Project.client_id` in Member 4's module. This is an inter-module relationship and is not declared in Member 2's current DDL. The integrated schema must use the same integer key and reference `client.client_id`.
5. Payments and reviews reach the client through the project/assignment relationships in Members 4 and 5. Member 2 does not duplicate client details in those tables.

## 3. Normalization notes

These notes assess the two tables as currently defined; Pavindu should align them to the final agreed ERD.

### Organization

- **1NF:** Each column stores a single value (for example, one organization name and one contact email per row); there are no repeating groups.
- **2NF:** The primary key is a single column, so no non-key field can depend on only part of a composite key.
- **3NF:** Non-key attributes describe the organization identified by `organization_id`. The organization name has a uniqueness rule. The client-specific contact details do not appear here, and organization attributes are not copied into each client row.

### Client

- **1NF:** Each field stores one value per client; names, email, status, and optional organization link are separate attributes.
- **2NF:** The primary key is a single column, so partial dependency on a composite key does not arise.
- **3NF:** Client attributes depend on `client_id`; organization details are kept in `organization` and referenced by `organization_id`, avoiding repeated organization data on every client row. Project, payment, and review details are held by their owning modules instead of being copied into `client`.

## 4. Items Pavindu must verify before using this draft

- Agree the final ERD and confirm that these identifiers and column names match the integrated database.
- The current DDL allows `client_type = 'Organization'` with a NULL `organization_id`, and allows `client_type = 'Individual'` with a non-NULL `organization_id`. Decide whether that is intended or add a constraint that enforces the chosen rule.
- The sample-data script currently uses literal `HASH_PLACEHOLDER_..` strings for client passwords. Those are not valid login hashes. Replace them with safe test hashes before demonstrating authentication; do not treat the placeholders as working credentials.
- Confirm MySQL/MariaDB compatibility for the chosen server version, especially the default expression on `registration_date` and CHECK enforcement.
- This draft does not verify the UI, authentication, project dashboard join, screenshots, test results, or the complete 15-heading technical summary. Those still need actual implementation/evidence from Member 2.

## Attribution

This draft was prepared by Sanuth (Member 6) from Member 2's committed DDL for integration support. Pavindu should review, amend, and claim only the parts he has personally checked and understands. Keep the group's required declaration of outside assistance accurate.
