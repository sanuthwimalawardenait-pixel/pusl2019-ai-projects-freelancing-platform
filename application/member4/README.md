# Member 4 - Project lifecycle app (Flask)

Screens: post project, requirements editor, browse projects, submit proposal, review proposals, select freelancer, status tracking, my assignments.
Login is a temporary "act as" selector until Members 1 and 2 provide the real login.

## Run
1. Create the database from `database/member4/` (see its README).
2. In this folder:
   - `python3 -m venv venv` then activate it (`source venv/bin/activate` on Linux, `venv\Scripts\activate` on Windows Command Prompt)
   - `pip install -r requirements.txt`
   - copy `.env.example` to `.env` and fill in your own database user and password
   - `flask --app app run --debug`
3. Open http://127.0.0.1:5000

Do not commit `.env`. The password in `.env.example` is only a placeholder.

## Manual test checklist
Post a project, add requirements, submit proposals as two freelancers, select one as the client (status becomes Assigned), then move the project to In Progress and Completed.
Failure cases: duplicate proposal, Suspended freelancer, proposal on a non-Open project, invalid status change.
