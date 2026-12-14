#!/bin/bash
# Double-click to get the newest version. The first time, macOS may block it: right-click this file -> Open -> Open.
# Everything is inside main() so bash reads it all before git pull can replace this file.
main() {
  cd "$(dirname "$0")"
  if ! git --version >/dev/null 2>&1; then
    echo "Git is not installed. See \"Getting a new version\" in README.md (or download the ZIP again)."
    read -p "Press Enter to close"; exit 1
  fi
  if [ ! -d .git ]; then
    echo "This folder was downloaded as a ZIP, so it can't update itself."
    echo "See \"Switching from the ZIP to Git\" in README.md."
    read -p "Press Enter to close"; exit 1
  fi
  echo "Getting the newest version..."
  if ! git pull; then
    echo; echo "Putting your notebook changes aside and trying again..."
    if git stash && git pull; then
      echo "NOTE: your notebook Step 1 settings went back to the examples. Type them in again."
    else
      echo; echo "The update didn't work. Check the internet connection and try again."
      read -p "Press Enter to close"; exit 1
    fi
  fi
  echo; echo "Done. Start the collector as usual (start_mac.command). Your results folder was not touched."
  read -p "Press Enter to close"; exit 0
}
main "$0"
