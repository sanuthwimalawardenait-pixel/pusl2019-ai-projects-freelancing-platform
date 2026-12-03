PAYMENT & REVIEW MANAGEMENT — FLASK STARTER

1. Extract this ZIP.
2. Open XAMPP Control Panel and start MySQL.
3. Check database ai_freelance_platform contains Payment and Review tables.
4. Open Command Prompt in this extracted folder.
5. Run these commands one by one:
   py -m venv venv
   venv\Scripts\activate
   py -m pip install -r requirements.txt
   py app.py
6. Open http://127.0.0.1:5000

Default database connection: localhost:3306, user root, blank password,
database ai_freelance_platform. If your settings differ, set DB_HOST,
DB_PORT, DB_USER, DB_PASSWORD and DB_NAME environment variables.

Pages: / (dashboard), /payments/new, /payments, /reviews/new, /reviews, /ratings.

The 10% fee is a working assumption, not a confirmed official rate.
The rating page currently groups client ratings by assignment because the
final freelancer-to-assignment relationship is not integrated yet.
This module records payment information only; it does not transfer money.
Authentication, permissions and final group-schema integration remain to do.
