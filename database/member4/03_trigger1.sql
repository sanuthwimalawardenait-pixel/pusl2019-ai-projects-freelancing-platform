USE ai_freelance_platform;

DROP TRIGGER IF EXISTS trg_project_status_on_assignment;

DELIMITER $$
CREATE TRIGGER trg_project_status_on_assignment
AFTER INSERT ON Project_Assignment
FOR EACH ROW
BEGIN
  UPDATE Project
     SET status = 'Assigned'
   WHERE project_id = NEW.project_id
     AND status = 'Open';

  UPDATE Proposal
     SET status = 'Accepted'
   WHERE proposal_id = NEW.proposal_id;

  UPDATE Proposal
     SET status = 'Rejected'
   WHERE project_id = NEW.project_id
     AND proposal_id <> NEW.proposal_id
     AND status = 'Pending';
END$$
DELIMITER ;