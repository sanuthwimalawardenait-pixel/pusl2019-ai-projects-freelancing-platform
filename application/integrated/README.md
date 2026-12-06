# Combined application

One server and one home page for the whole platform. It loads each member's own app from `application/memberN/app.py` without changing it, and mounts it under its own path:

| Path | Module | Owner |
|---|---|---|
| `/clients/` | Client Management | Member 2 |
| `/skills/` | AI Skills and Services | Member 3 |
| `/projects/` | Projects and Proposals | Member 4 |
| `/payments/` | Payments and Reviews | Member 5 |
| `/admin/` | Administration and Reporting | Member 6 |

Integration by Member 6 (Sanuth), drafted with AI assistance (Claude, Anthropic) and tested by Member 6.

## Run it

1. Load the database once: `mysql -u root -p < database/full_install.sql`
2. From this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export DB_PASSWORD='your MySQL password'
python run.py
```

3. Open http://127.0.0.1:5000

`check_integrated.py` signs in to each module and opens its main pages through the combined app (read-only). Run it with the same environment variables.

## Known limits

- **No single sign-in yet.** Each module keeps its own entry: Member 2 client sign-in, Member 4 and Member 5 demo user switches, Member 6 administrator sign-in. Each module has its own session cookie, so they don't interfere.
- **Member 1 (Freelancer Management) has no application in the repository.**
- Member 2 writes some links as `"/page"` instead of `url_for()`. `run.py` adds the module path to those links. Once Member 2 switches to `url_for()`, that rewrite can be removed. (Member 5 switched on 6 Dec.)
- Member 2's database connection uses `localhost` with user `root` and doesn't read `DB_HOST`, `DB_PORT` or `DB_USER`, so it needs MySQL on the default port.
- The member pages don't link back to this home page. Use the browser's address bar or the Back button.
