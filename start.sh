#!/bin/bash

# JARVIS AI Assistant Startup Script (Linux/Mac)

echo ""
echo "================================================================================"
echo "                  JARVIS AI ASSISTANT - PROFESSIONAL EDITION"
echo "================================================================================"
echo ""
echo "Starting your intelligent automation partner..."
echo ""

# Check if virtual environment exists
if [ ! -f ".venv/bin/python" ]; then
    echo "[ERROR] Virtual environment not found!"
    echo "Please run: python3 -m venv .venv"
    echo "Then: source .venv/bin/activate"
    echo "Then: pip install -r requirements.txt"
    exit 1
fi

echo "[1/3] Checking prerequisites..."
sleep 1
echo "     - Virtual environment: OK"
echo "     - Python: OK"

echo ""
echo "[2/3] Important reminders:"
echo "     - LM Studio should be running on http://127.0.0.1:1234"
echo "     - Model should be loaded (qwen2.5-7b-instruct recommended)"
echo "     - If not started, please start LM Studio first!"
echo ""

sleep 2

echo "[3/3] Launching JARVIS AI Assistant..."
echo ""

# Start the application
.venv/bin/python app.py

# If app exits
echo ""
echo "================================================================================"
echo "Application closed."
echo "================================================================================"
echo ""
