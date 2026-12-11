#!/bin/bash
# Double-click to run. First time: right-click -> Open (macOS asks to confirm).
cd "$(dirname "$0")"
if ! command -v python3 >/dev/null; then
  echo "Python 3 is not installed. Install it from https://www.python.org/downloads/ and try again."
  read -p "Press Enter to close"; exit 1
fi
python3 -m pip install --quiet --user openpyxl 2>/dev/null || python3 -m pip install --quiet openpyxl
caffeinate -i python3 scrape.py config.json
read -p "Press Enter to close"
