# Member 3 - AI Skills and Services app (Flask)

Pages for the AI catalogue: browse skills and services, a freelancer's own skills and services,
search freelancers by skill, and admin maintenance of the catalogue.
Same stack as Members 4 and 5: **Flask + mysql-connector + MySQL (XAMPP)**, database `ai_freelance_platform`.

Login is a temporary "Acting as freelancer" picker (`DEMO_MODE=true`) until Member 1 provides the real login.

## Pages (all under `/catalogue`)

| URL | Page | Requirement |
| --- | --- | --- |
| `/catalogue/` | Browse the catalogue by category and keyword | FR2 |
| `/catalogue/my-skills` | Freelancer adds several skills at once, updates or removes them; duplicates get a clear message | FR3, FR5, FR6 |
| `/catalogue/my-services` | Freelancer adds services with their own rate (LKR) and delivery days | FR4, FR5 |
| `/catalogue/search` | Find active freelancers who have ALL (or ANY) chosen skills, at a minimum level, by service or category | FR7 |
| `/catalogue/admin` | Admin adds, edits, deactivates and deletes categories, skills and services. Items in use can't be deleted | FR1, FR9 |
| `/catalogue/requirement-dropdowns` | The skill/service drop-downs Member 4's requirement form should use (active items only) | FR8 |

## Files

```
app.py                Starts the app (only needed when running this module on its own)
m3_routes.py          All pages, as one Blueprint "m3" (easy to add to the combined app)
catalogue_model.py    ALL the SQL for this module, parameterised queries only
db.py                 One MySQL connection per request (settings from .env)
helpers.py            CSRF protection, input checks, friendly database error messages, DEMO_MODE
templates/m3_*.html   Pages (Jinja); m3_macros.html has the reusable drop-down
static/m3_style.css
tests/m3_app_checks.py  36 automatic checks of every page and action
```

## Run

1. Create the database with the SQL in `database/member3/` (see its README), in XAMPP's MySQL.
2. In this folder:
   - `python -m venv venv` then activate it (`venv\Scripts\activate` on Windows, `source venv/bin/activate` on Linux/Mac)
   - `pip install -r requirements.txt`
   - copy `.env.example` to `.env` and set your database user and password
   - `flask --app app run --debug --port 5003`
3. Open http://127.0.0.1:5003 (it goes to `/catalogue/`).

Demo tips: freelancer #8 Hiruni has 2 skills (good for adding more); #9 Amaya is Suspended (shows the blocked-account case).

Tests: on a freshly loaded database run `python tests/m3_app_checks.py` (it changes data). Expected: `36 of 36 passed`.

## For the combined app

```python
from m3_routes import m3
import db as m3_db
app.register_blueprint(m3)                 # adds every /catalogue page
app.teardown_appcontext(m3_db.close_db)
```

- **Member 1:** after login set `session["freelancer_id"]`, then set `DEMO_MODE=false`.
  Member 4's "act as" login (`session["role"] == "freelancer"` + `session["user_id"]`) is also understood.
  Profile page: `catalogue_model.freelancer_skills(id)` and `freelancer_services(id)`.
- **Member 4:** your requirement form should only offer **active** skills/services:
  `catalogue_model.active_skills()` / `active_services()`, or add `WHERE is_active = 1` to your
  `SELECT ... FROM ai_skill` / `ai_service` queries. The drop-down macro is in `templates/m3_macros.html`.
- **Member 6:** link the admin dashboard to `/catalogue/admin`; admin login should set `session["role"] = "admin"`.
