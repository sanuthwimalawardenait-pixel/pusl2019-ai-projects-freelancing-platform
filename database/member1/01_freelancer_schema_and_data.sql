-- Member 1 (Shenal): Freelancer Management - freelancer and freelancer_profile tables.
-- Table design, constraints and sample data are Shenal's (his SQL Server script SQLQuery1.sql).
-- Shenal also wrote his own MySQL version (schema_member1_mysql.sql, 8 Dec); his email format check
-- (chk_freelancer_email) is taken from it. Member 6 (Sanuth) merged it with the shared-database version
-- and added freelancers 11 and 12, which Member 3's catalogue data links to.
-- Load it first, on a clean ai_freelance_platform database.
USE ai_freelance_platform;

CREATE TABLE IF NOT EXISTS freelancer (
  freelancer_id INT NOT NULL AUTO_INCREMENT,
  first_name VARCHAR(50) NOT NULL,
  last_name VARCHAR(50) NOT NULL,
  full_name VARCHAR(101) GENERATED ALWAYS AS (CONCAT(first_name, ' ', last_name)) STORED,
  email VARCHAR(100) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  phone VARCHAR(20) NULL,
  country VARCHAR(50) NULL,
  registration_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  account_status VARCHAR(20) NOT NULL DEFAULT 'Active',
  CONSTRAINT pk_freelancer PRIMARY KEY (freelancer_id),
  CONSTRAINT uq_freelancer_email UNIQUE (email),
  CONSTRAINT chk_freelancer_status
    CHECK (account_status IN ('Active', 'Suspended', 'Inactive')),
  CONSTRAINT chk_freelancer_email
    CHECK (email REGEXP '^[^@ ]+@[^@ ]+\\.[^@ ]+$')
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS freelancer_profile (
  profile_id INT NOT NULL AUTO_INCREMENT,
  freelancer_id INT NOT NULL,
  headline VARCHAR(150) NOT NULL,
  biography TEXT NULL,
  years_experience INT NOT NULL DEFAULT 0,
  hourly_rate DECIMAL(10,2) NOT NULL DEFAULT 0.00,
  portfolio_details TEXT NULL,
  availability_status VARCHAR(20) NOT NULL DEFAULT 'Available',
  CONSTRAINT pk_freelancer_profile PRIMARY KEY (profile_id),
  CONSTRAINT uq_freelancer_profile_owner UNIQUE (freelancer_id),
  CONSTRAINT chk_profile_experience CHECK (years_experience >= 0),
  CONSTRAINT chk_profile_hourly_rate CHECK (hourly_rate >= 0),
  CONSTRAINT chk_profile_availability
    CHECK (availability_status IN ('Available', 'Busy', 'Unavailable')),
  CONSTRAINT fk_profile_freelancer FOREIGN KEY (freelancer_id)
    REFERENCES freelancer(freelancer_id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Demo password for these sample accounts: DemoPass!2026
-- This is the bcrypt hash supplied in Member 1's SQL Server version.
INSERT INTO freelancer (first_name, last_name, email, password_hash, phone, country)
SELECT s.first_name, s.last_name, s.email, s.password_hash, s.phone, s.country
FROM (
  SELECT 'John' AS first_name, 'Silva' AS last_name, 'john@gmail.com' AS email,
         '$2y$12$DZiB6kCWItfHndbrbIfTXepWK48yIGeo0qW/lFd8VB63NU16IXCkC' AS password_hash,
         '0711111111' AS phone, 'Sri Lanka' AS country
  UNION ALL SELECT 'Kamal','Perera','kamal@gmail.com','$2y$12$DZiB6kCWItfHndbrbIfTXepWK48yIGeo0qW/lFd8VB63NU16IXCkC','0722222222','Sri Lanka'
  UNION ALL SELECT 'Nimal','Fernando','nimal@gmail.com','$2y$12$DZiB6kCWItfHndbrbIfTXepWK48yIGeo0qW/lFd8VB63NU16IXCkC','0733333333','Sri Lanka'
  UNION ALL SELECT 'Anne','Smith','anne@gmail.com','$2y$12$DZiB6kCWItfHndbrbIfTXepWK48yIGeo0qW/lFd8VB63NU16IXCkC','0744444444','United Kingdom'
  UNION ALL SELECT 'David','Brown','david@gmail.com','$2y$12$DZiB6kCWItfHndbrbIfTXepWK48yIGeo0qW/lFd8VB63NU16IXCkC','0755555555','United States'
  UNION ALL SELECT 'Sara','Lee','sara@gmail.com','$2y$12$DZiB6kCWItfHndbrbIfTXepWK48yIGeo0qW/lFd8VB63NU16IXCkC','0766666666','Canada'
  UNION ALL SELECT 'Peter','John','peter@gmail.com','$2y$12$DZiB6kCWItfHndbrbIfTXepWK48yIGeo0qW/lFd8VB63NU16IXCkC','0777777777','Australia'
  UNION ALL SELECT 'Ayesha','Khan','ayesha@gmail.com','$2y$12$DZiB6kCWItfHndbrbIfTXepWK48yIGeo0qW/lFd8VB63NU16IXCkC','0788888888','Pakistan'
  UNION ALL SELECT 'Ravi','Kumar','ravi@gmail.com','$2y$12$DZiB6kCWItfHndbrbIfTXepWK48yIGeo0qW/lFd8VB63NU16IXCkC','0799999999','India'
  UNION ALL SELECT 'Chris','Taylor','chris@gmail.com','$2y$12$DZiB6kCWItfHndbrbIfTXepWK48yIGeo0qW/lFd8VB63NU16IXCkC','0700000000','United Kingdom'
  -- Freelancers 11 and 12 match Member 3's catalogue data, which links skills/services to ids 1-12.
  UNION ALL SELECT 'Chathuri','Dissanayake','chathuri.d@example.lk','$2y$12$DZiB6kCWItfHndbrbIfTXepWK48yIGeo0qW/lFd8VB63NU16IXCkC','0712121212','Sri Lanka'
  UNION ALL SELECT 'Yasiru','Karunaratne','yasiru.k@example.lk','$2y$12$DZiB6kCWItfHndbrbIfTXepWK48yIGeo0qW/lFd8VB63NU16IXCkC','0713131313','Sri Lanka'
) AS s
WHERE NOT EXISTS (
  SELECT 1 FROM freelancer f WHERE f.email = s.email
);

INSERT INTO freelancer_profile
  (freelancer_id, headline, biography, years_experience, hourly_rate, portfolio_details, availability_status)
SELECT f.freelancer_id, s.headline, s.biography, s.years_experience, s.hourly_rate, s.portfolio_details, s.availability_status
FROM (
  SELECT 'john@gmail.com' AS email, 'Web Developer' AS headline, 'Experienced Full Stack Web Developer' AS biography, 3 AS years_experience, 20.00 AS hourly_rate, 'Portfolio A' AS portfolio_details, 'Available' AS availability_status
  UNION ALL SELECT 'kamal@gmail.com','Graphic Designer','Creative Graphic Designer',4,18.00,'Portfolio B','Busy'
  UNION ALL SELECT 'nimal@gmail.com','Mobile App Developer','Android and iOS Specialist',5,25.00,'Portfolio C','Available'
  UNION ALL SELECT 'anne@gmail.com','UI UX Designer','Modern User Interface Designer',2,15.00,'Portfolio D','Available'
  UNION ALL SELECT 'david@gmail.com','Database Developer','SQL Server Expert',6,30.00,'Portfolio E','Busy'
  UNION ALL SELECT 'sara@gmail.com','Content Writer','Professional SEO Writer',3,12.00,'Portfolio F','Available'
  UNION ALL SELECT 'peter@gmail.com','Video Editor','Professional Video Editing Services',4,22.00,'Portfolio G','Unavailable'
  UNION ALL SELECT 'ayesha@gmail.com','Digital Marketer','Digital Marketing Specialist',5,28.00,'Portfolio H','Available'
  UNION ALL SELECT 'ravi@gmail.com','Software Engineer','Enterprise Application Developer',7,35.00,'Portfolio I','Busy'
  UNION ALL SELECT 'chris@gmail.com','Data Analyst','Business Intelligence and Analytics',3,24.00,'Portfolio J','Available'
  UNION ALL SELECT 'chathuri.d@example.lk','Speech and Vision Engineer','OCR and speech transcription projects',3,26.00,'Portfolio K','Available'
  UNION ALL SELECT 'yasiru.k@example.lk','Junior ML Developer','Entry-level machine learning and data work',1,10.00,'Portfolio L','Available'
) AS s
JOIN freelancer f ON f.email = s.email
WHERE NOT EXISTS (
  SELECT 1 FROM freelancer_profile p WHERE p.freelancer_id = f.freelancer_id
);

SELECT COUNT(*) AS freelancer_count FROM freelancer;
SELECT COUNT(*) AS profile_count FROM freelancer_profile;
