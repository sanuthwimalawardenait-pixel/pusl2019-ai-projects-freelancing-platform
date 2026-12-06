-- PUSL2019 Coursework C1 - Member 5: Payment and Review Management
-- TEST-ONLY MOCK OF MEMBER 4'S Project_Assignment  (kept in its own folder, away from the integration scripts)
--
-- WARNING: this file DROPS Project_Assignment, Payment and Review and re-creates the mock.
-- NEVER run it on a database that holds Member 4's real Project_Assignment table.
-- On the real group database run Member 4's own scripts (database/member4/01_ddl.sql ... 05_sample_data.sql)
-- and then the scripts in the integration folder. Use this file only on a separate test database.
--
-- The columns, NOT NULL rules, defaults and CHECK rules copy the final table that Member 4 (Umal) sent.
-- His FOREIGN KEYS to Project, freelancer and Proposal are left out here because those tables do not exist
-- in this test database. The 10 rows copy his sample assignments (1 to 10): 7 Active, 2 Completed (3 and 9),
-- 1 Cancelled (5). His end_date values were not fully visible, so the end_date values below are PLACEHOLDERS.

CREATE DATABASE IF NOT EXISTS ai_freelance_platform;
USE ai_freelance_platform;

DROP TABLE IF EXISTS Review;
DROP TABLE IF EXISTS Payment;
DROP TABLE IF EXISTS Project_Assignment;

CREATE TABLE Project_Assignment (
  assignment_id  INT PRIMARY KEY AUTO_INCREMENT,
  project_id     INT NOT NULL UNIQUE,
  freelancer_id  INT NOT NULL,
  proposal_id    INT NOT NULL UNIQUE,
  agreed_amount  DECIMAL(12,2) NOT NULL CHECK (agreed_amount > 0),
  start_date     DATE NOT NULL,
  end_date       DATE NOT NULL,
  assignment_status VARCHAR(20) NOT NULL DEFAULT 'Active',
  payment_progress_status ENUM('Unpaid','Partially Paid','Paid') NOT NULL DEFAULT 'Unpaid',
  CONSTRAINT chk_asg_dates CHECK (end_date >= start_date),
  CONSTRAINT chk_asg_status CHECK (assignment_status IN ('Active','Completed','Cancelled'))
) ENGINE=InnoDB;

INSERT INTO Project_Assignment
(assignment_id, project_id, freelancer_id, proposal_id, agreed_amount, start_date, end_date, assignment_status)
VALUES
(1,   2, 1,  4, 4100.00, '2026-12-01', '2027-01-31', 'Active'),
(2,   3, 2,  7, 3700.00, '2026-12-05', '2027-02-05', 'Active'),
(3,   4, 3,  9, 1700.00, '2026-11-01', '2026-12-15', 'Completed'),
(4,   6, 5, 12, 5400.00, '2026-12-10', '2027-02-10', 'Active'),
(5,   8, 1, 15, 4600.00, '2026-10-20', '2026-12-20', 'Cancelled'),
(6,   9, 3, 16, 2800.00, '2026-12-15', '2027-02-15', 'Active'),
(7,  12, 4, 21, 5000.00, '2026-12-01', '2027-01-31', 'Active'),
(8,  13, 2, 23, 3200.00, '2026-12-02', '2027-02-02', 'Active'),
(9,  14, 1, 24, 4300.00, '2026-11-01', '2027-01-15', 'Completed'),
(10, 15, 5, 26, 3800.00, '2026-12-05', '2027-02-05', 'Active');
