@echo off
REM Double-click to start.
cd /d "%~dp0"
python -c "import sys; sys.exit(sys.version_info < (3, 8))" >nul 2>nul
if errorlevel 1 (
  echo Python is not installed.
  echo Install it from https://www.python.org/downloads/ and on the first screen TICK "Add python.exe to PATH".
  echo Then double-click this file again.
  pause
  exit /b 1
)
echo Getting things ready (only slow the first time)...
python -m pip install --quiet --disable-pip-version-check notebook openpyxl pandas
echo Opening the notebook in your browser. KEEP THIS WINDOW OPEN while you work (closing it stops the notebook).
python -m notebook egram_collector.ipynb
pause
