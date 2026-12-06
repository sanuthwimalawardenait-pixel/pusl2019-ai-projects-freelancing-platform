@echo off
REM Member 5 - the same tests on a SEPARATE local test database (m5_verify_test, mock Project_Assignment).
REM It never touches ai_freelance_platform.
cd /d "%~dp0"
set MYSQL="C:\xampp\mysql\bin\mysql.exe"
py -m pip install -r requirements_automation.txt || goto :fail
py verify_member5.py --mysql %MYSQL% --user root || goto :fail
echo LOCAL TEST DONE.
pause
goto :eof
:fail
pause
exit /b 1
