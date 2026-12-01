@echo off
title NAIJA DRIFT - Nigerian Street Racing
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Python was not found. Install Python 3.10+ from https://www.python.org/downloads/
  echo Make sure to tick "Add Python to PATH" during installation.
  pause
  exit /b 1
)
py -m pip install -r requirements.txt
if errorlevel 1 (
  echo Could not install the game dependency. Check your internet connection and try again.
  pause
  exit /b 1
)
py main.py
if errorlevel 1 pause
