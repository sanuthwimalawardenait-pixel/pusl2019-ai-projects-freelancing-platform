@echo off
REM Member 5 - whole shared-database run (Windows + XAMPP). Start Apache AND MySQL in XAMPP first.
REM Rebuilds YOUR OWN LOCAL ai_freelance_platform from database\full_install.sql, adds Umal's 07 file,
REM loads Member 5's files, runs every test, checks the app, takes screenshots and updates the Word reports.
cd /d "%~dp0"
set MYSQL="C:\xampp\mysql\bin\mysql.exe"
set DB_USER=root
set DB_PASSWORD=
py -m pip install -r requirements_automation.txt || goto :fail
py -m playwright install chromium || goto :fail
py run_shared_db.py --mysql %MYSQL% --user %DB_USER% --password "%DB_PASSWORD%" || goto :fail
echo.
echo ALL DONE. Next: push_my_work.bat (from your own GitHub account).
pause
goto :eof
:fail
echo.
echo SOMETHING FAILED - read the message above.
pause
exit /b 1
