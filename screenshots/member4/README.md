# Member 4 Screenshots

Evidence for the Project, Requirements, Proposals and Assignments module (Member 4).
Database: `ai_freelance_platform` (scripts in `database/member4/`). Application: Flask app in `application/member4/`.
The report that uses these files is `docs/member4/Member_4_Technical_Summary.docx`.

## SQL evidence (MariaDB terminal)

| File | What it shows |
|---|---|
| SQL SS/M4_Fig01_CREATE_Project.png | CREATE TABLE output for Project |
| SQL SS/M4_Fig02_CREATE_Project_Requirement.png | CREATE TABLE output for Project_Requirement with foreign keys |
| SQL SS/M4_Fig03_CREATE_Proposal.png | CREATE TABLE output for Proposal with the UNIQUE constraint |
| SQL SS/M4_Fig04_CREATE_Project_Assignment.png | CREATE TABLE output for Project_Assignment |
| SQL SS/M4_Fig05_Sample_Project_data.png | Sample Project data (15 rows, mixed statuses) |
| SQL SS/M4_Fig06_Sample_Requirement_data.png | Sample Project_Requirement data |
| SQL SS/M4_Fig07_Sample_Proposal_data.png | Sample Proposal data (26 rows) |
| SQL SS/M4_Fig08_Sample_Assignment_data.png | Sample Project_Assignment data (10 rows) |
| SQL SS/M4_Fig09_Trigger_create.png | Trigger 1 creation (trg_project_status_on_assignment) |
| SQL SS/M4_Fig10_Trigger_before.png | Project 10 status is Open before the assignment insert |
| SQL SS/M4_Fig11_Trigger_after.png | Project 10 status is Assigned after the insert (trigger fired) |
| SQL SS/M4_Fig12_SP_create.png | Stored Procedure 1 creation (sp_create_project) |
| SQL SS/M4_Fig13_SP_valid_call.png | Valid procedure call returning the new project id |
| SQL SS/M4_Fig14_SP_invalid_client.png | Procedure error for an unknown client |
| SQL SS/M4_Fig15_SP_invalid_budget.png | Procedure error for budget = 0 |
| SQL SS/M4_Fig16_SP_invalid_deadline.png | Procedure error for a past deadline |

## Application screens (Flask app)

| File | What it shows |
|---|---|
| Application ss/Client/M4_Fig17_UI_post_project.png | Client posting a project |
| Application ss/Client/M4_Fig18_UI_requirements_editor.png | Requirements editor with skill and service drop-downs |
| Application ss/Client/M4_Fig18b_UI_requirements_edit.png | Editing an existing requirement |
| Application ss/FreeLancer/M4_Fig19_UI_browse_projects.png | Freelancer browsing and filtering Open projects |
| Application ss/FreeLancer/M4_Fig20_UI_submit_proposal.png | Freelancer submitting a proposal |
| Application ss/FreeLancer/M4_Fig20_UI_submit_proposal_Nimali_Silva.png | Second freelancer submitting a proposal on the same project |
| Application ss/Client/M4_Fig21_UI_review_proposals.png | Client reviewing the proposals for a project |
| Application ss/Client/M4_Fig22_UI_select_freelancer.png | Client selecting a freelancer (assignment details) |
| Application ss/Client/M4_Fig23_UI_status_tracking.png | Project status after selection (Assigned) with the assignment record |

The screens use a temporary "act as" user selector until the integrated login from Members 1 and 2 is available.

## Tests and contribution

| File | What it shows |
|---|---|
| SQL SS/fig24/ (M4_Fig24a_T1_valid_call_new_id.png to M4_Fig24y_T13_deadline_check.png, 25 files) | Output of `database/member4/06_tests.sql` on a fresh `full_install.sql`, in test order (M4-T1 to M4-T13), captured in 25 crops; each name gives the test |
| SQL SS/M4_Fig25_GitHub_commits.png | GitHub commit history showing Member 4's contribution |

## Folder layout
```
screenshots/member4/
  README.md
  SQL SS/            Fig01 to Fig16, M4_Fig25_GitHub_commits.png, fig24/ (test output crops)
  Application ss/
    Client/          Fig17, 18, 21, 22, 23
    FreeLancer/      Fig19, 20 (two)
    MainDashboard.png  the temporary user-selector page (extra)
```

## Notes
- Fig10 and Fig11 (Trigger 1 before/after) use **Project 10**: an assignment was inserted manually for project 10 (freelancer 5, proposal 18). The test evidence in `SQL SS/fig24/` (tests M4-T6 and M4-T12) uses **Project 5**, taken from `06_tests.sql`. Both show the same trigger behaviour on different projects.
- All screenshots are real output from the scripts and application in this repository. None are edited or mocked up.
- File names match the list in `docs/member4/MEMBER4_File_Index.docx`.
