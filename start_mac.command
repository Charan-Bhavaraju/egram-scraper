#!/bin/bash
# Double-click to start. The first time, macOS may block it: right-click this file -> Open -> Open.
cd "$(dirname "$0")"
if ! command -v python3 >/dev/null || ! python3 -c "import sys; sys.exit(sys.version_info < (3, 8))" 2>/dev/null; then
  echo "Python 3 is not installed. Install it from https://www.python.org/downloads/ and double-click this file again."
  read -p "Press Enter to close"; exit 1
fi
echo "Getting things ready (only slow the first time)..."
python3 -m pip install --quiet --disable-pip-version-check notebook openpyxl pandas 2>/dev/null \
  || python3 -m pip install --quiet --disable-pip-version-check --user notebook openpyxl pandas
echo "Opening the notebook in your browser. KEEP THIS WINDOW OPEN while you work (closing it stops the notebook)."
caffeinate -i python3 -m notebook egram_collector.ipynb
