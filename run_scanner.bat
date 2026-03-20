@echo off
cd /d "%~dp0"

echo.
echo  Nifty 500 Swing Scanner
echo  -----------------------

if not exist ".venv\Scripts\python.exe" (
    echo  [ERROR] Virtual environment not found.
    echo  Run this first: python -m venv .venv
    echo  Then: .venv\Scripts\pip install -r requirements.txt
    pause
    exit /b 1
)

start "" http://localhost:5000
timeout /t 2 /nobreak >nul

.venv\Scripts\python.exe main.py

pause
