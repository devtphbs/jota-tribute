@echo off
setlocal
cd /d "%~dp0"

if not exist "YNWA.mp3" (
    echo YNWA.mp3 is missing. Keep it in the same folder as this build script.
    pause
    exit /b 1
)

echo Installing build requirements...
py -m pip install --upgrade pip
if errorlevel 1 goto failed
py -m pip install PySide6 PyInstaller
if errorlevel 1 goto failed

echo Building JotaTribute.exe with YNWA.mp3 included...
py -m PyInstaller --noconfirm --clean --onefile --windowed --name JotaTribute --add-data "YNWA.mp3;." --collect-all PySide6 JotaTribute.py
if errorlevel 1 goto failed

echo.
echo Build complete: dist\JotaTribute.exe
echo Move the EXE to a permanent folder and run it once to enable Windows startup.
pause
exit /b 0

:failed
echo.
echo Build failed. Check that Python 3.11 or newer is installed and added to PATH.
pause
exit /b 1
