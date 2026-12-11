@echo off
REM Double-click to run.
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 (
  echo Python is not installed. Install it from https://www.python.org/downloads/
  echo During install, TICK "Add python.exe to PATH". Then try again.
  pause
  exit /b 1
)
python -m pip install --quiet openpyxl
python scrape.py config.json
pause
