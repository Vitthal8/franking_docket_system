#!/bin/bash
# Quick run script for Linux/Mac

# Activate virtual environment if it exists
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
fi

# Run the application
python3 main.py
