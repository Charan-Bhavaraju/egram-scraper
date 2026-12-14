@echo off
REM Double-click to get the newest version.
REM The steps are one ( ) block so Windows reads them all before git pull can replace this file.
cd /d "%~dp0"
(
  git --version >nul 2>nul
  if errorlevel 1 (
    echo Git is not installed. See "Getting a new version" in README.md, or download the ZIP again.
    pause
    exit /b 1
  )
  if not exist .git (
    echo This folder was downloaded as a ZIP, so it can't update itself.
    echo See "Switching from the ZIP to Git" in README.md.
    pause
    exit /b 1
  )
  echo Getting the newest version...
  git pull
  if errorlevel 1 (
    echo.
    echo Putting your notebook changes aside and trying again...
    git stash
    git pull
    if errorlevel 1 (
      echo.
      echo The update didn't work. Check the internet connection and try again.
      pause
      exit /b 1
    )
    echo NOTE: your notebook Step 1 settings went back to the examples. Type them in again.
  )
  echo.
  echo Done. Start the collector as usual ^(start_windows.bat^). Your results folder was not touched.
  pause
  exit /b 0
)
