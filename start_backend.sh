#!/bin/bash

# Elderly Bed Monitoring System - Quick Start Script (Linux/Mac)

echo ""
echo "============================================================"
echo "Elderly Bed Fall Detection System - Quick Start"
echo "============================================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python3 is not installed"
    echo "Install: brew install python3  (Mac) or apt-get install python3 (Linux)"
    exit 1
fi

echo "[✓] Python found"
echo ""

# Create backend virtual environment
echo "[1/5] Setting up backend environment..."
cd backend

if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "[✓] Virtual environment created"
else
    echo "[✓] Virtual environment already exists"
fi

# Activate virtual environment
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to activate virtual environment"
    exit 1
fi

echo "[✓] Virtual environment activated"
echo ""

# Install dependencies
echo "[2/5] Installing dependencies..."
pip install -r requirements.txt -q
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to install dependencies"
    exit 1
fi

echo "[✓] Dependencies installed"
echo ""

# Create .env file if it doesn't exist
echo "[3/5] Checking configuration..."
if [ ! -f ".env" ]; then
    cp ../.env.example .env
    echo "[✓] Created .env file - PLEASE EDIT WITH YOUR SETTINGS!"
else
    echo "[✓] .env file already exists"
fi

echo ""

# Initialize database
echo "[4/5] Initializing database..."
python -c "from app import app, db; app.app_context().push(); db.create_all(); print('[✓] Database initialized')"

echo ""

# Start backend server
echo "[5/5] Starting backend server..."
echo ""
echo "============================================================"
echo "Backend Server Starting..."
echo "API URL: http://localhost:5000"
echo "Initialize System: POST /api/init"
echo "============================================================"
echo ""

python app.py

# On Mac/Linux, user can Ctrl+C to stop
