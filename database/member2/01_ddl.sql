CREATE TABLE organization (
  organization_id   INT AUTO_INCREMENT PRIMARY KEY,
  organization_name VARCHAR(100) NOT NULL UNIQUE,
  industry          VARCHAR(60),
  website           VARCHAR(150),
  country           VARCHAR(100),
  contact_email     VARCHAR(100),
  registration_date DATE NOT NULL DEFAULT (CURRENT_DATE),
  CONSTRAINT chk_org_email CHECK (contact_email IS NULL OR contact_email LIKE '%_@_%._%')
);

CREATE TABLE client (
  client_id         INT AUTO_INCREMENT PRIMARY KEY,
  first_name        VARCHAR(50)  NOT NULL,
  last_name         VARCHAR(50)  NOT NULL,
  email             VARCHAR(100) NOT NULL UNIQUE,
  password_hash     VARCHAR(255) NOT NULL,
  phone             VARCHAR(20),
  country           VARCHAR(100),
  client_type       VARCHAR(20)  NOT NULL,
  organization_id   INT NULL,
  registration_date DATE NOT NULL DEFAULT (CURRENT_DATE),
  account_status    VARCHAR(20)  NOT NULL DEFAULT 'Active',
  CONSTRAINT chk_client_type    CHECK (client_type IN ('Individual','Organization')),
  CONSTRAINT chk_account_status CHECK (account_status IN ('Active','Suspended','Inactive')),
  CONSTRAINT fk_client_org FOREIGN KEY (organization_id)
    REFERENCES organization(organization_id)
);