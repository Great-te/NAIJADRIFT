@echo off
title Build NAIJA DRIFT for Windows
cd /d "%~dp0"
py -3.12 --version >nul 2>nul
if errorlevel 1 (
  echo Python 3.12 was not found. Install Python 3.12 64-bit first.
  echo https://www.python.org/downloads/release/python-31210/
  pause
  exit /b 1
)
echo Installing game and packaging tools...
py -3.12 -m pip install --upgrade pip
py -3.12 -m pip install -r requirements.txt pyinstaller
if errorlevel 1 goto failed
echo Building NAIJA_DRIFT.exe...
py -3.12 -m PyInstaller --noconfirm --clean --onefile --windowed --name NAIJA_DRIFT main.py
if errorlevel 1 goto failed
echo.
echo BUILD COMPLETE: dist\NAIJA_DRIFT.exe
echo Copy the EXE anywhere you want and double-click it to play.
pause
exit /b 0
:failed
echo Build failed. Check the messages above and try again.
pause
exit /b 1
