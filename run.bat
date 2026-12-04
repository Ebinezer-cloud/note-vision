@echo off
title NoteVision AI
cd /d "%~dp0"
echo ==========================================
echo          NoteVision AI - Launcher
echo ==========================================
where py >nul 2>nul
if %errorlevel%==0 (
  set PY=py
) else (
  where python >nul 2>nul
  if errorlevel 1 (
    echo Python was not found. Install Python 3.10 or newer and enable Add Python to PATH.
    pause
    exit /b 1
  )
  set PY=python
)
%PY% -m pip install --upgrade pip
%PY% -m pip install -r requirements.txt
if errorlevel 1 (
  echo Dependency installation failed. Check your internet connection and Python installation.
  pause
  exit /b 1
)
echo.
echo Starting NoteVision AI at http://127.0.0.1:5000
start "" http://127.0.0.1:5000
%PY% app.py
pause
