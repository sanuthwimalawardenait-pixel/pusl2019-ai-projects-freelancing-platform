# Member 1: Freelancer Management

Freelancer registration, sign-in, dashboard and profile editing on the shared MySQL database.

The pages, form fields, validation rules and styling are from Shenal's PHP module, which ran on SQL Server. Member 6 ported it to Flask and MySQL (8 Dec 2026, with AI assistance from Claude, Anthropic) so it runs with the rest of the platform. Passwords are stored as bcrypt hashes, so the sample accounts' PHP hashes still work.

## Pages

| Path | Page |
|---|---|
| `/register` | Create an account (the profile is created in the same transaction) |
| `/login`, `/logout` | Sign in with email and password; only Active accounts get in |
| `/dashboard` | Account status, experience, availability, number of profiles, average client rating |
| `/profile` | Edit headline, biography, experience, hourly rate, availability and portfolio |

## Run

Load `database/full_install.sql` first. Then:

```
pip install -r requirements.txt
DB_PASSWORD=yourpassword python app.py      # http://127.0.0.1:5001
```

`DB_HOST`, `DB_PORT`, `DB_USER` and `DB_NAME` can also be set. In the combined app (`application/integrated/run.py`) this module is at `/freelancers/`.
