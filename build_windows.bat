@echo off
title Build NAIJA DRIFT for Windows
cd /d "%~dp0"
echo Installing game and packaging tools...
py -m pip install -r requirements.txt pyinstaller
if errorlevel 1 goto failed
echo Building NAIJA_DRIFT.exe...
py -m PyInstaller --noconfirm --clean --onefile --windowed --name NAIJA_DRIFT main.py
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
