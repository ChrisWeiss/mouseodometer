@echo off
REM Run script for Mouse Odometer with virtual environment (Windows)

REM Check if virtual environment exists
if not exist "venv" (
    echo Virtual environment not found. Running setup...
    call setup_venv.bat
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Run the mouse odometer
python mouse_odometer.py
