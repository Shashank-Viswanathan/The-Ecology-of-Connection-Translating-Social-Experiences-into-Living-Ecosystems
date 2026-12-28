@echo off
setlocal
cd /d "%~dp0"
py -3 ecosystem_generator.py
if errorlevel 1 (
  echo.
  echo Generation failed. Check points.json and your Python installation.
  pause
  exit /b 1
)
start "" "ecosystem.html"
echo.
echo Opened ecosystem.html. You can edit points.json and run this file again.
pause
