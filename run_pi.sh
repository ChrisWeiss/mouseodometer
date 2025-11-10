#!/bin/bash
# Run script for Mouse Odometer on Raspberry Pi
# Headless, no venv required
#
# Copyright (c) 2025 Mouse Odometer Project
# MIT License - see LICENSE file for details

# Check for required permissions
if ! groups $USER | grep -q input; then
    echo "Warning: User not in 'input' group. Mouse access may be limited."
    echo "Run: sudo usermod -a -G input $USER"
    echo "Then logout and login again."
    echo ""
    echo "Continuing anyway..."
fi

# No virtualenv activation; using system python3

# Run the mouse odometer with Pi-specific optimizations
echo "Starting Mouse Odometer on Raspberry Pi..."
echo "Press Ctrl+C to stop."
# Help message
if [ "$1" = "--help" ] || [ "$1" = "-h" ]; then
    echo ""
    echo "Usage: ./run_pi.sh [--device PATH]"
    echo "  --device PATH        Explicit input device (e.g., /dev/input/event4 or /dev/input/mice)"
    echo ""
    echo "For diagnostics, run: python3 mouse_odometer.py --check"
    exit 0
fi

# Set environment variables for better Pi performance
export PYTHONUNBUFFERED=1
export OMP_NUM_THREADS=1

# Run the mouse odometer
python3 mouse_odometer.py "$@"
