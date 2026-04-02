@echo off
REM Elderly Bed Monitoring System - Quick Start Script
REM This script sets up and starts the system

echo.
echo ============================================================
echo Elderly Bed Fall Detection System - Quick Start
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org
    pause
    exit /b 1
)

echo [✓] Python found
echo.

REM Create backend virtual environment
echo [1/5] Setting up backend environment...
cd backend
if not exist venv (
    python -m venv venv
    echo [✓] Virtual environment created
) else (
    echo [✓] Virtual environment already exists
)

REM Activate virtual environment
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [ERROR] Failed to activate virtual environment
    pause
    exit /b 1
)

echo [✓] Virtual environment activated
echo.

REM Install dependencies
echo [2/5] Installing dependencies...
pip install -r requirements.txt -q
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)

echo [✓] Dependencies installed
echo.

REM Create .env file if it doesn't exist
echo [3/5] Checking configuration...
if not exist .env (
    copy ..\env.example .env
    echo [✓] Created .env file - PLEASE EDIT WITH YOUR SETTINGS!
) else (
    echo [✓] .env file already exists
)

echo.

REM Initialize database
echo [4/5] Initializing database...
python -c "from app import app, db; app.app_context().push(); db.create_all(); print('[✓] Database initialized')"

echo.

REM Start backend server
echo [5/5] Starting backend server...
echo.
echo ============================================================
echo Backend Server Starting...
echo API URL: http://localhost:5000
echo Initialize System: POST /api/init
echo ============================================================
echo.

python app.py

pause
