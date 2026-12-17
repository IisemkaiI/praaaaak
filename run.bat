@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Creating local Python environment...
  py -m venv .venv
  if errorlevel 1 (echo Install Python 3.10+ and try again.& pause & exit /b 1)
)
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 (echo Could not install Django. Check your internet connection.& pause & exit /b 1)
.venv\Scripts\python.exe manage.py migrate
if errorlevel 1 (pause & exit /b 1)
.venv\Scripts\python.exe manage.py seed_demo_catalog
if errorlevel 1 (pause & exit /b 1)
echo Site is starting at http://127.0.0.1:8000/
.venv\Scripts\python.exe manage.py runserver
pause
