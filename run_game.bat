@echo off
title NAIJA DRIFT - Nigerian Street Racing
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Python Launcher was not found.
  echo Install Python 3.12 64-bit from https://www.python.org/downloads/release/python-31210/
  echo Make sure to enable the Python Launcher during installation.
  pause
  exit /b 1
)
py -3.12 --version >nul 2>nul
if errorlevel 1 (
  echo Python 3.12 was not found.
  echo Your current Python 3.15 is too new for the available Pygame Windows package.
  echo Install Python 3.12 64-bit from https://www.python.org/downloads/release/python-31210/
  echo Then run this file again.
  pause
  exit /b 1
)
py -3.12 -m pip install --upgrade pip
py -3.12 -m pip install -r requirements.txt
if errorlevel 1 (
  echo Could not install Pygame. Check your internet connection and try again.
  pause
  exit /b 1
)
py -3.12 main.py
if errorlevel 1 pause
