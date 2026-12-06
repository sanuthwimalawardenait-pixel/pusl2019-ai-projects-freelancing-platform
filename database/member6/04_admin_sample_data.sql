-- Member 6 Admin sample data - MySQL/MariaDB
-- Prepared by Sanuth (Member 6). Run after 01_admin_table.sql.
-- Drafted with AI assistance (Claude, Anthropic, 6 Dec 2026); reviewed and tested by Member 6.
--
-- Demo password for every sample admin account: AdminDemo!2026
-- The stored value is a Werkzeug scrypt hash of that password, the same format
-- create_admin.py writes and the Member 6 login checks. These are demo
-- accounts for the coursework database only; never reuse this password.

USE ai_freelance_platform;

-- Ten accounts covering every role and every account status, so the admin
-- pages and the account-status CHECK constraint can be demonstrated.
INSERT INTO `admin` (full_name, email, password_hash, admin_role, created_date, account_status) VALUES
('Sanuth Wimalawardena', 'sanuth.admin@aifreelance.lk',  'scrypt:32768:8:1$RFO6HIswKeEHOww9$85a238eaff9f5a02952b3c6896ad47622be0fca4e6e6803ea2eb98b55e0bca9612aaa8fe26ebeebf07287c73bca6b5052469f3b914b9bc1a02c8d29b00b96126', 'Platform Admin', '2026-09-01', 'Active'),
('Dilani Rajapaksha',    'dilani.admin@aifreelance.lk',  'scrypt:32768:8:1$RFO6HIswKeEHOww9$85a238eaff9f5a02952b3c6896ad47622be0fca4e6e6803ea2eb98b55e0bca9612aaa8fe26ebeebf07287c73bca6b5052469f3b914b9bc1a02c8d29b00b96126', 'Platform Admin', '2026-09-01', 'Active'),
('Kasun Jayawardena',    'kasun.support@aifreelance.lk', 'scrypt:32768:8:1$RFO6HIswKeEHOww9$85a238eaff9f5a02952b3c6896ad47622be0fca4e6e6803ea2eb98b55e0bca9612aaa8fe26ebeebf07287c73bca6b5052469f3b914b9bc1a02c8d29b00b96126', 'Support',        '2026-09-05', 'Active'),
('Tharushi Perera',      'tharushi.support@aifreelance.lk','scrypt:32768:8:1$RFO6HIswKeEHOww9$85a238eaff9f5a02952b3c6896ad47622be0fca4e6e6803ea2eb98b55e0bca9612aaa8fe26ebeebf07287c73bca6b5052469f3b914b9bc1a02c8d29b00b96126', 'Support',        '2026-09-12', 'Active'),
('Ishara Gunasekara',    'ishara.support@aifreelance.lk','scrypt:32768:8:1$RFO6HIswKeEHOww9$85a238eaff9f5a02952b3c6896ad47622be0fca4e6e6803ea2eb98b55e0bca9612aaa8fe26ebeebf07287c73bca6b5052469f3b914b9bc1a02c8d29b00b96126', 'Support',        '2026-10-01', 'Inactive'),
('Nuwan Wickramasinghe', 'nuwan.finance@aifreelance.lk', 'scrypt:32768:8:1$RFO6HIswKeEHOww9$85a238eaff9f5a02952b3c6896ad47622be0fca4e6e6803ea2eb98b55e0bca9612aaa8fe26ebeebf07287c73bca6b5052469f3b914b9bc1a02c8d29b00b96126', 'Finance',        '2026-09-03', 'Active'),
('Hiruni Senanayake',    'hiruni.finance@aifreelance.lk','scrypt:32768:8:1$RFO6HIswKeEHOww9$85a238eaff9f5a02952b3c6896ad47622be0fca4e6e6803ea2eb98b55e0bca9612aaa8fe26ebeebf07287c73bca6b5052469f3b914b9bc1a02c8d29b00b96126', 'Finance',        '2026-09-20', 'Active'),
('Ruwan Bandara',        'ruwan.finance@aifreelance.lk', 'scrypt:32768:8:1$RFO6HIswKeEHOww9$85a238eaff9f5a02952b3c6896ad47622be0fca4e6e6803ea2eb98b55e0bca9612aaa8fe26ebeebf07287c73bca6b5052469f3b914b9bc1a02c8d29b00b96126', 'Finance',        '2026-10-15', 'Suspended'),
('Amaya Fonseka',        'amaya.admin@aifreelance.lk',   'scrypt:32768:8:1$RFO6HIswKeEHOww9$85a238eaff9f5a02952b3c6896ad47622be0fca4e6e6803ea2eb98b55e0bca9612aaa8fe26ebeebf07287c73bca6b5052469f3b914b9bc1a02c8d29b00b96126', 'Platform Admin', '2026-10-20', 'Active'),
('Sachin Herath',        'sachin.support@aifreelance.lk','scrypt:32768:8:1$RFO6HIswKeEHOww9$85a238eaff9f5a02952b3c6896ad47622be0fca4e6e6803ea2eb98b55e0bca9612aaa8fe26ebeebf07287c73bca6b5052469f3b914b9bc1a02c8d29b00b96126', 'Support',        '2026-11-02', 'Suspended');

SELECT admin_role, account_status, COUNT(*) AS admins
FROM `admin`
GROUP BY admin_role, account_status
ORDER BY admin_role, account_status;
