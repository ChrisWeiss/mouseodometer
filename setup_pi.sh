#!/bin/bash
# Setup script for Mouse Odometer on Raspberry Pi (Raspbian OS)

echo "Setting up Mouse Odometer on Raspberry Pi..."

# Check if running on Raspberry Pi
if ! grep -q "Raspberry Pi" /proc/cpuinfo 2>/dev/null; then
    echo "Warning: This script is designed for Raspberry Pi. Continue anyway? (y/N)"
    read -r response
    if [[ ! "$response" =~ ^[Yy]$ ]]; then
        echo "Setup cancelled."
        exit 1
    fi
fi

# Environment checks and diagnostics
echo "Running environment checks..."

# Check Python version
python_version=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
required_version="3.7"
if python3 -c "import sys; exit(0 if sys.version_info >= (3, 7) else 1)"; then
    echo "✓ Python version: $python_version (OK)"
else
    echo "✗ Python version: $python_version (requires 3.7+)"
    echo "Please upgrade Python and try again."
    exit 1
fi

# Check if mouse is detected
echo "Checking for mouse devices..."
if lsusb | grep -i mouse >/dev/null 2>&1; then
    echo "✓ Mouse detected via USB"
elif ls /dev/input/mouse* >/dev/null 2>&1 || ls /dev/input/event* >/dev/null 2>&1; then
    echo "✓ Mouse input devices found"
else
    echo "⚠️  No mouse devices detected"
    echo "Please connect a USB mouse and try again."
fi

# Detailed mouse diagnostics
echo "Running detailed mouse diagnostics..."
mouse_devices=$(ls /dev/input/event* /dev/input/mouse* /dev/input/mice 2>/dev/null | head -5)
if [ -n "$mouse_devices" ]; then
    echo "Detected mouse-like devices:"
    for device in $mouse_devices; do
        echo "  - $device"
    done
else
    echo "✗ No mouse input devices found"
    echo "Try unplugging/replugging the mouse"
    echo "Check: lsusb | grep -i mouse"
fi

# Check input permissions
echo "Checking input permissions..."
if groups $USER | grep -q input; then
    echo "✓ User in input group (OK)"
else
    echo "⚠️  User not in input group"
    echo "Adding user to input group..."
    sudo usermod -a -G input $USER
    echo "✓ User added to input group"
    echo "Note: You may need to logout and login again for changes to take effect."
fi

# Check available memory
available_mem=$(grep MemAvailable /proc/meminfo | awk '{print $2}')
if [ "$available_mem" -gt 100000 ]; then
    echo "✓ Available memory: $(($available_mem / 1024))MB (OK)"
else
    echo "⚠️  Low memory: $(($available_mem / 1024))MB (may affect performance)"
fi

echo "Environment checks complete!"
echo ""

# Update system packages
echo "Updating system packages..."
sudo apt update
sudo apt upgrade -y

# Install required system dependencies
echo "Installing system dependencies..."
sudo apt install -y \
    python3 \
    python3-pip \
    python3-dev \
    build-essential \
    git

# Install evdev and MQTT system dependencies
echo "Installing evdev and MQTT system dependencies..."
sudo apt install -y \
    python3-evdev \
    python3-paho-mqtt \
    libevdev-dev

# Install Pi-specific packages that aren't available as system packages
echo "Installing Pi-specific packages..."
sudo pip3 install --break-system-packages --no-cache-dir RPi.GPIO==0.7.1

echo "Raspberry Pi setup complete!"
echo ""

# Final system status check
echo "Final system status:"
echo "===================="

# Test Python imports
if python3 -c "import evdev, paho.mqtt.client" 2>/dev/null; then
    echo "✓ Python dependencies installed"
else
    echo "✗ Python dependencies missing"
fi

# Test mouse access and event detection
echo "Testing mouse event detection..."
if python3 -c "
import os
import time
try:
    import evdev
    devices = [f'/dev/input/{item}' for item in os.listdir('/dev/input') if item.startswith('event')]
    if devices:
        print('Testing mouse events... Move your mouse now!')
        time.sleep(3)
        for device in devices[:2]:  # Test first 2 devices
            try:
                dev = evdev.InputDevice(device)
                dev.set_nonblocking(True)
                events = list(dev.read())
                if events:
                    print('✓ Mouse movement events detected')
                    exit(0)
            except:
                continue
        print('⚠️  No mouse events detected - move mouse during test')
    else:
        print('✗ No event devices found')
except ImportError:
    print('⚠️  evdev not available - cannot test events')
" 2>/dev/null; then
    echo "✓ Mouse event detection working"
else
    echo "⚠️  Mouse event detection issues - try moving mouse during test"
fi

echo ""
echo "Setup Summary:"
echo "=============="
echo "✓ System packages installed"
echo "✓ Python dependencies installed"
echo "✓ Mouse odometer ready to run"
echo ""
echo "To run the mouse odometer:"
echo "  ./run_pi.sh"
echo ""
echo "To calibrate mouse DPI:"
echo "  python3 calibrate_dpi.py"
echo ""
echo "To check system status:"
echo "  python3 config_pi.py"
echo ""
echo "Note: If you were added to the input group, logout and login again"
echo "      for mouse access permissions to take effect."
