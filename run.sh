#!/bin/bash
# Run script for Mouse Odometer with virtual environment

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Running setup..."
    ./setup_venv.sh
fi

# Activate virtual environment
source venv/bin/activate

# Run the mouse odometer
python mouse_odometer.py
