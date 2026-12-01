-- AI-GENERATED REFERENCE DRAFT
-- Member 6: Admin table
-- Review and adapt against the group's approved ERD before use.
-- Assumptions: MySQL/MariaDB; account_status values follow the shared guide.
-- If admin login is not implemented, password_hash may be omitted.

CREATE TABLE IF NOT EXISTS Admin (
    admin_id       INT AUTO_INCREMENT PRIMARY KEY,
    full_name      VARCHAR(100) NOT NULL,
    email          VARCHAR(100) NOT NULL UNIQUE,
    password_hash  VARCHAR(255) NULL,
    admin_role     VARCHAR(30) NOT NULL,
    created_date   DATE NOT NULL DEFAULT (CURRENT_DATE),
    account_status VARCHAR(20) NOT NULL DEFAULT 'Active',

    CONSTRAINT chk_admin_role
        CHECK (admin_role IN ('Platform Admin', 'Support', 'Finance')),
    CONSTRAINT chk_admin_status
        CHECK (account_status IN ('Active', 'Suspended', 'Inactive'))
);
