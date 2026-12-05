# Member 5 – Payment and Review Flask Application

This folder contains the Flask application for the Payment and Review module.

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

3. Open http://127.0.0.1:5000.

Configure the database connection with `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, and `DB_NAME` environment variables. Do not commit passwords or populated environment files.

The app includes dashboard, payment, review, and ratings pages. The current 10% platform fee is a working assumption; confirm it with the group before final integration. This module records payment information and does not transfer money. Authentication and final schema integration still need to be confirmed against the group's combined database.
