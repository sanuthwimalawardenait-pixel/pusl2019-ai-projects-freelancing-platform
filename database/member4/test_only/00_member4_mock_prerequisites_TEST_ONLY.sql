-- TEST-ONLY: stand-ins for the other members' tables so Member 4 can be tested alone.
-- Do NOT include this in the integrated group script.
CREATE DATABASE IF NOT EXISTS ai_freelance_platform CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE ai_freelance_platform;

DROP TABLE IF EXISTS client, freelancer, ai_skill, ai_service;

CREATE TABLE client (
  client_id       INT PRIMARY KEY AUTO_INCREMENT,
  first_name      VARCHAR(60)  NOT NULL,
  last_name       VARCHAR(60)  NOT NULL,
  email           VARCHAR(150) NOT NULL UNIQUE,
  account_status  VARCHAR(20)  NOT NULL DEFAULT 'Active'
    CHECK (account_status IN ('Active','Suspended'))
);

CREATE TABLE freelancer (
  freelancer_id   INT PRIMARY KEY AUTO_INCREMENT,
  full_name       VARCHAR(100) NOT NULL,
  email           VARCHAR(150) NOT NULL UNIQUE,
  account_status  VARCHAR(20)  NOT NULL DEFAULT 'Active'
    CHECK (account_status IN ('Active','Suspended'))
);

CREATE TABLE ai_skill (
  skill_id    INT PRIMARY KEY AUTO_INCREMENT,
  skill_name  VARCHAR(100) NOT NULL,
  category    VARCHAR(50),
  is_active   TINYINT(1) NOT NULL DEFAULT 1
);

CREATE TABLE ai_service (
  service_id    INT PRIMARY KEY AUTO_INCREMENT,
  service_name  VARCHAR(100) NOT NULL,
  category      VARCHAR(50),
  is_active     TINYINT(1) NOT NULL DEFAULT 1
);

-- Stand-in sample rows (TEST ONLY)
INSERT INTO client (first_name, last_name, email, account_status) VALUES
('TechNova', 'Solutions', 'hello@technova.lk', 'Active'),
('GreenLeaf', 'AgriTech', 'info@greenleaf.lk', 'Active'),
('Lanka', 'Digital Services', 'contact@lankadigital.lk', 'Active'),
('Suspended', 'Client Co', 'suspended@example.com', 'Suspended');

INSERT INTO freelancer (full_name, email, account_status) VALUES
('Kasun Perera',        'kasun.p@example.lk',    'Active'),
('Nimali Silva',        'nimali.s@example.lk',   'Active'),
('Ruwan Fernando',      'ruwan.f@example.lk',    'Active'),
('Dilini Jayawardena',  'dilini.j@example.lk',   'Active'),
('Tharindu Bandara',    'tharindu.b@example.lk', 'Active'),
('Suspended Freelancer','suspended.f@example.lk','Suspended');

INSERT INTO ai_skill (skill_name, category) VALUES
('Natural Language Processing', 'NLP'),
('Computer Vision',             'CV'),
('Machine Learning',            'ML'),
('Deep Learning',               'DL'),
('Data Science',                'DS'),
('Speech Recognition',          'Speech');

INSERT INTO ai_service (service_name, category) VALUES
('Chatbot Development',      'NLP'),
('Image Classification',     'CV'),
('Predictive Analytics',     'ML'),
('Text Analytics',           'NLP');

