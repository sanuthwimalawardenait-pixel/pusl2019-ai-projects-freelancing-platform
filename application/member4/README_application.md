# Member 4 - Project Lifecycle Application (Client and Freelancer screens)

A Flask web application for the project lifecycle of the AI Projects and Services Freelancing Platform (PUSL2019).
Clients post projects and choose a freelancer. Freelancers browse projects and submit proposals.
The database rules (trigger, stored procedure and guard triggers) live in `database/member4/`; this app calls them.

## What each user can do

**Client**
- Post a project (title, description, budget, deadline) using the stored procedure `sp_create_project`
- See "My projects" with status, requirement count and proposal count
- Add and remove project requirements (skill and/or service from the catalogue)
- Review all proposals for their own project
- Select one freelancer (creates the assignment; Trigger 1 sets the statuses)
- Move the project through Assigned, In Progress, Completed or Cancelled

**Freelancer**
- Browse Open projects with filters (keyword, skill, service, minimum and maximum budget) and sorting
- Open a project to see its details and requirements
- Submit one proposal per project (cover letter, amount, estimated days)
- See "My assignments"

Login is a temporary "act as" selector (Select user page) until the integrated login from Members 1 and 2 exists.

## Rules the app and database enforce
- One proposal per freelancer per project (duplicates are rejected with a readable message)
- Proposals only on Open projects, and only by Active freelancers
- Only Active clients can post projects; budget must be above 0; the deadline cannot be in the past
- Only the owning client can edit requirements, review proposals, select a freelancer or change status
- Selecting a freelancer is one transaction: if anything fails, nothing is saved
- Only allowed status changes are offered: Assigned to In Progress to Completed, or Cancelled from Open, Assigned or In Progress
- All database queries are parameterised (no SQL built from user text)

## Pages

| Page | Address | Who |
|---|---|---|
| Select user | `/switch-user` | everyone |
| Post project | `/projects/new` | client |
| My projects | `/projects/mine` | client |
| Requirements editor | `/projects/<id>/requirements` | client (owner) |
| Browse projects | `/projects/browse` | everyone |
| Project detail | `/projects/<id>` | everyone |
| Submit proposal | `/projects/<id>/propose` | freelancer |
| Review proposals | `/projects/<id>/proposals` | client (owner) |
| Select freelancer | `/projects/<id>/proposals/<proposal_id>/select` | client (owner) |
| Status tracking | `/projects/<id>/status` | client (owner) |
| My assignments | `/assignments/mine` | freelancer |

## Folder layout
```
application/member4/
  app.py            routes and application logic
  db.py             database connection and query helpers
  templates/        HTML pages (one per screen)
  static/style.css  styling
  requirements.txt  Python packages
  .env.example      settings template (copy to .env)
```

## Requirements
- Python 3.10 or newer
- MariaDB 10.5 or newer (the scripts use CHECK constraints and DEFAULT (CURRENT_DATE))

## Set up and run

1. Create the database. From `database/member4/` run the scripts in order: the other members' tables first (`client`, `freelancer`, `ai_skill`, `ai_service`), then `01_ddl.sql` to `05_sample_data.sql`. For solo testing use `test_only/00_member4_mock_prerequisites_TEST_ONLY.sql` first.
2. In this folder, create a virtual environment and install the packages.

   Linux:
   ```
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
   Windows (Command Prompt):
   ```
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and fill in your own values:
   ```
   DB_HOST=127.0.0.1
   DB_PORT=3306
   DB_USER=your_db_user
   DB_PASSWORD=your_password_here
   DB_NAME=ai_freelance_platform
   SECRET_KEY=any-long-random-text
   ```
   Do not commit `.env`.
4. Start the app and open http://127.0.0.1:5004
   ```
   flask --app app run --debug --port 5004
   ```

## Quick test walk-through
1. Select user, then continue as client TechNova Solutions. Post a project.
2. Add a skill and a service on the requirements page.
3. Switch to freelancer Kasun Perera, browse, open the project and submit a proposal. Repeat as Nimali Silva.
4. Switch back to the client, open the proposals and select a freelancer. The project becomes Assigned.
5. On the status page move the project to In Progress, then Completed.

Failure cases to try: submit a second proposal as the same freelancer, submit as the Suspended freelancer, submit a proposal on an Assigned project, and post a project with budget 0.

## Troubleshooting

| Problem | Fix |
|---|---|
| "Database problem" page or Access denied | Check `DB_USER`, `DB_PASSWORD` and `DB_NAME` in `.env`, and that MariaDB is running |
| `flask: command not found` | Activate the virtual environment first |
| Port 5004 in use | `flask --app app run --debug --port 5014` |
| Empty drop-downs or missing clients | The catalogue and client tables must contain rows (load the sample or stand-in data) |

## AI use
This application was generated with AI assistance (AGY and Claude), then run, tested and reviewed by the author. This is declared in Section 15 of the technical summary.
