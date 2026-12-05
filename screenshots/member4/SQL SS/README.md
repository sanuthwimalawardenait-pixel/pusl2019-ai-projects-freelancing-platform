# Member 4 Screenshots

Evidence for the Project, Requirements, Proposals and Assignments module (Member 4).
Database: `ai_freelance_platform` (scripts in `database/member4/`). Application: Flask app in `application/member4/`.
The report that uses these files is `docs/member4/Member_4_Technical_Summary.docx`.

## SQL evidence (MariaDB terminal)

| File | What it shows |
|---|---|
| M4_Fig01_CREATE_Project.png | CREATE TABLE output for Project |
| M4_Fig02_CREATE_Project_Requirement.png | CREATE TABLE output for Project_Requirement with foreign keys |
| M4_Fig03_CREATE_Proposal.png | CREATE TABLE output for Proposal with the UNIQUE constraint |
| M4_Fig04_CREATE_Project_Assignment.png | CREATE TABLE output for Project_Assignment |
| M4_Fig05_Sample_Project_data.png | Sample Project data (15 rows, mixed statuses) |
| M4_Fig06_Sample_Requirement_data.png | Sample Project_Requirement data |
| M4_Fig07_Sample_Proposal_data.png | Sample Proposal data (26 rows) |
| M4_Fig08_Sample_Assignment_data.png | Sample Project_Assignment data (10 rows) |
| M4_Fig09_Trigger_create.png | Trigger 1 creation (trg_project_status_on_assignment) |
| M4_Fig10_Trigger_before.png | Project 10 status is Open before the assignment insert |
| M4_Fig11_Trigger_after.png | Project 10 status is Assigned after the insert (trigger fired) |
| M4_Fig12_SP_create.png | Stored Procedure 1 creation (sp_create_project) |
| M4_Fig13_SP_valid_call.png | Valid procedure call returning the new project id |
| M4_Fig14_SP_invalid_client.png | Procedure error for an unknown client |
| M4_Fig15_SP_invalid_budget.png | Procedure error for budget = 0 |
| M4_Fig16_SP_invalid_deadline.png | Procedure error for a past deadline |

## Application screens (Flask app)

| File | What it shows |
|---|---|
| M4_Fig17_UI_post_project.png | Client posting a project |
| M4_Fig18_UI_requirements_editor.png | Requirements editor with skill and service drop-downs |
| M4_Fig19_UI_browse_projects.png | Freelancer browsing and filtering Open projects |
| M4_Fig20_UI_submit_proposal.png | Freelancer submitting a proposal |
| M4_Fig20_UI_submit_proposal_Nimali_Silva.png | Second freelancer submitting a proposal on the same project |
| M4_Fig21_UI_review_proposals.png | Client reviewing the proposals for a project |
| M4_Fig22_UI_select_freelancer.png | Client selecting a freelancer (assignment details) |
| M4_Fig23_UI_status_tracking.png | Project status after selection (Assigned) with the assignment record |

The screens use a temporary "act as" user selector until the integrated login from Members 1 and 2 is available.

## Tests and contribution

| File | What it shows |
|---|---|
| fig24/24a.png to fig24/24x.png | Output of `database/member4/06_tests.sql`, in test order (M4-T1 to M4-T12), captured in 22 crops |
| M4_Fig25_GitHub_commits.png | GitHub commit history showing Member 4's contribution |

## Notes
- Fig10 and Fig11 (Trigger 1 before/after) use **Project 10**: an assignment was inserted manually for project 10 (freelancer 5, proposal 18). The test evidence in `fig24/` (tests M4-T6 and M4-T12) uses **Project 5**, taken from `06_tests.sql`. Both show the same trigger behaviour on different projects.
- All screenshots are real output from the scripts and application in this repository. None are edited or mocked up.
- File names match the list in `docs/member4/MEMBER4_File_Index.docx`.
