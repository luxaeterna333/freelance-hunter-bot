@echo off
cd /d "%~dp0"

echo === Freelance Hunter Bot ===
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo Python not found! Install Python 3.12+
    pause
    exit /b 1
)

REM Create venv if not exists
if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
)

REM Activate and install
call .venv\Scripts\activate.bat
pip install -r requirements.txt --quiet

echo.
echo Starting bot...
python main.py
pause
