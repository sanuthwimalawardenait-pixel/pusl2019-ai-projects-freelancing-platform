USE ai_freelance_platform;

DROP TABLE IF EXISTS Project_Assignment, Proposal, Project_Requirement, Project;

CREATE TABLE Project (
  project_id    INT PRIMARY KEY AUTO_INCREMENT,
  client_id     INT NOT NULL,
  title         VARCHAR(150) NOT NULL,
  description   TEXT NOT NULL,
  budget        DECIMAL(12,2) NOT NULL CHECK (budget > 0),
  posted_date   DATE NOT NULL DEFAULT (CURRENT_DATE),
  deadline_date DATE NOT NULL,
  status        VARCHAR(20) NOT NULL DEFAULT 'Open',
  CONSTRAINT chk_deadline CHECK (deadline_date >= posted_date),
  CONSTRAINT chk_proj_status CHECK (status IN
    ('Open','Assigned','In Progress','Completed','Cancelled')),
  CONSTRAINT fk_proj_client FOREIGN KEY (client_id)
    REFERENCES client(client_id)
);

CREATE TABLE Project_Requirement (
  requirement_id INT PRIMARY KEY AUTO_INCREMENT,
  project_id     INT NOT NULL,
  skill_id       INT NULL,
  service_id     INT NULL,
  minimum_level  VARCHAR(20) NULL,
  notes          VARCHAR(255) NULL,
  CONSTRAINT fk_req_project FOREIGN KEY (project_id)
    REFERENCES Project(project_id),
  CONSTRAINT fk_req_skill FOREIGN KEY (skill_id)
    REFERENCES ai_skill(skill_id),
  CONSTRAINT fk_req_service FOREIGN KEY (service_id)
    REFERENCES ai_service(service_id),
  CONSTRAINT chk_skill_or_service CHECK (skill_id IS NOT NULL OR service_id IS NOT NULL)
);

CREATE TABLE Proposal (
  proposal_id    INT PRIMARY KEY AUTO_INCREMENT,
  project_id     INT NOT NULL,
  freelancer_id  INT NOT NULL,
  cover_letter   TEXT NOT NULL,
  proposed_amount DECIMAL(12,2) NOT NULL CHECK (proposed_amount > 0),
  estimated_days INT NOT NULL CHECK (estimated_days > 0),
  submitted_date DATE NOT NULL DEFAULT (CURRENT_DATE),
  status         VARCHAR(20) NOT NULL DEFAULT 'Pending',
  CONSTRAINT uq_one_proposal UNIQUE (project_id, freelancer_id),
  CONSTRAINT chk_prop_status CHECK (status IN
    ('Pending','Accepted','Rejected','Withdrawn')),
  CONSTRAINT fk_prop_project FOREIGN KEY (project_id)
    REFERENCES Project(project_id),
  CONSTRAINT fk_prop_freelancer FOREIGN KEY (freelancer_id)
    REFERENCES freelancer(freelancer_id)
);

CREATE TABLE Project_Assignment (
  assignment_id  INT PRIMARY KEY AUTO_INCREMENT,
  project_id     INT NOT NULL UNIQUE,
  freelancer_id  INT NOT NULL,
  proposal_id    INT NOT NULL UNIQUE,
  agreed_amount  DECIMAL(12,2) NOT NULL CHECK (agreed_amount > 0),
  start_date     DATE NOT NULL,
  end_date       DATE NOT NULL,
  assignment_status VARCHAR(20) NOT NULL DEFAULT 'Active',
  payment_progress_status ENUM('Unpaid','Partially Paid','Paid') NOT NULL DEFAULT 'Unpaid', -- used by Member 5's payment trigger
  CONSTRAINT chk_asg_dates CHECK (end_date >= start_date),
  CONSTRAINT chk_asg_status CHECK (assignment_status IN
    ('Active','Completed','Cancelled')),
  CONSTRAINT fk_asg_project FOREIGN KEY (project_id)
    REFERENCES Project(project_id),
  CONSTRAINT fk_asg_freelancer FOREIGN KEY (freelancer_id)
    REFERENCES freelancer(freelancer_id),
  CONSTRAINT fk_asg_proposal FOREIGN KEY (proposal_id)
    REFERENCES Proposal(proposal_id)
);