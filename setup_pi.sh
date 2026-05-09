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

# Update system packages
echo "Updating system packages..."
sudo apt update
sudo apt upgrade -y

# Install required system dependencies
echo "Installing system dependencies..."
sudo apt install -y \
    python3 \
    python3-pip \
    python3-venv \
    python3-dev \
    libx11-dev \
    libxtst-dev \
    libxext-dev \
    libxrender-dev \
    libxrandr-dev \
    libxss-dev \
    libxi-dev \
    libxinerama-dev \
    libxcursor-dev \
    libxcomposite-dev \
    libxdamage-dev \
    libxfixes-dev \
    libxrandr-dev \
    libxss-dev \
    libxtst-dev \
    libx11-xcb-dev \
    libxcb-util0-dev \
    libxcb-icccm4-dev \
    libxcb-image0-dev \
    libxcb-keysyms1-dev \
    libxcb-randr0-dev \
    libxcb-render-util0-dev \
    libxcb-xinerama0-dev \
    libxcb-xkb-dev \
    libxkbcommon-x11-dev \
    build-essential \
    git

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements with Pi-specific optimizations
echo "Installing Python dependencies..."
pip install --no-cache-dir -r requirements.txt

# Install additional Pi-specific packages if needed
echo "Installing Pi-specific packages..."
pip install --no-cache-dir RPi.GPIO

echo "Raspberry Pi setup complete!"
echo ""
echo "To activate the virtual environment, run:"
echo "  source venv/bin/activate"
echo ""
echo "To deactivate, run:"
echo "  deactivate"
echo ""
echo "To run the mouse odometer:"
echo "  python mouse_odometer.py"
echo ""
echo "Note: You may need to grant permissions for mouse access:"
echo "  sudo usermod -a -G input \$USER"
echo "  (Then logout and login again)"
