# Member 5 – Payment and Review Flask Application

This folder contains the Flask application for the Payment and Review module. The application source and templates were submitted by Member 5 (Chamath) and staged by Member 6 as integration support; the GitHub commit records the person who staged the files, not a claim that Member 6 authored the module.

## Run locally

1. Start MySQL/MariaDB and create or load the database using the reviewed SQL scripts described in [the shared setup guide](../../database/README_SHARED_SETUP.md).
2. Create a virtual environment and install dependencies:

   macOS/Linux:
   ```sh
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   python app.py
   ```

   Windows PowerShell:
   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   py -m pip install -r requirements.txt
   py app.py
   ```

3. Open http://127.0.0.1:5005.

Configure the database connection with `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, and `DB_NAME` environment variables. Do not commit passwords or populated environment files.

The app includes dashboard, payment, review and ratings pages. It was run against the shared database built from `database/full_install.sql` on 6 Dec 2026, and every page opened without a database error (12 of 12 app checks; see `database/member5/automation/`). The 10% platform fee was agreed by the group. This module records payment information and does not transfer money.

## Login session

As agreed with the group leader until the group has a real login, the pages read `session["role"]` (`Client` or `Freelancer`) and `session["user_id"]`. A switch labelled **Demo role**, with a User ID box in the top bar, sets these two keys for testing. It is not real authentication. When the group login is added, it only has to set the same two keys after sign-in.

## Combined app

All links, the fee lookup and the role-switch redirect use `url_for()` (Member 6's patch `docs/member6/handover/patches/member5_links_and_review_message.patch`, merged with the session change above). So the module works under `/payments/` in `application/integrated/` without any link rewriting. All 7 pages and `/payments/api/fee` were checked there on 6 Dec 2026.
