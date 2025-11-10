#!/bin/bash
# Install Mouse Odometer as a systemd service for auto-start on boot
#
# Copyright (c) 2025 Mouse Odometer Project
# MIT License - see LICENSE file for details

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}Mouse Odometer Service Installer${NC}"
echo "=================================="

# Check if running as root
if [ "$EUID" -eq 0 ]; then
    echo -e "${RED}Error: Do not run this script as root. Run as regular user.${NC}"
    exit 1
fi

# Get the current directory (should be the mouseodometer directory)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVICE_NAME="mouse-odometer"
SERVICE_FILE="$SCRIPT_DIR/$SERVICE_NAME.service"
SYSTEMD_DIR="/etc/systemd/system"
INSTALLED_SERVICE="$SYSTEMD_DIR/$SERVICE_NAME.service"

echo "Installing Mouse Odometer service..."
echo "Project directory: $SCRIPT_DIR"

# Check if service file exists
if [ ! -f "$SERVICE_FILE" ]; then
    echo -e "${RED}Error: Service file not found: $SERVICE_FILE${NC}"
    exit 1
fi

# Check if user is in input group
if ! groups $USER | grep -q input; then
    echo -e "${YELLOW}Warning: User '$USER' is not in 'input' group.${NC}"
    echo "This may cause permission issues accessing mouse devices."
    echo "To fix this, run:"
    echo "  sudo usermod -a -G input $USER"
    echo "  Then logout and login again."
    echo ""
    read -p "Continue anyway? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Update service file with correct paths
echo "Updating service file with current paths..."
sed "s|/home/cweiss/mouseodometer|$SCRIPT_DIR|g" "$SERVICE_FILE" > "/tmp/$SERVICE_NAME.service"

# Copy service file to systemd directory
echo "Installing service file..."
sudo cp "/tmp/$SERVICE_NAME.service" "$INSTALLED_SERVICE"

# Set proper permissions
sudo chmod 644 "$INSTALLED_SERVICE"

# Reload systemd daemon
echo "Reloading systemd daemon..."
sudo systemctl daemon-reload

# Enable the service
echo "Enabling service for auto-start on boot..."
sudo systemctl enable "$SERVICE_NAME"

echo ""
echo -e "${GREEN}Service installed successfully!${NC}"
echo ""
echo "Service commands:"
echo "  Start service:    sudo systemctl start $SERVICE_NAME"
echo "  Stop service:     sudo systemctl stop $SERVICE_NAME"
echo "  Restart service:  sudo systemctl restart $SERVICE_NAME"
echo "  Check status:     sudo systemctl status $SERVICE_NAME"
echo "  View logs:        sudo journalctl -u $SERVICE_NAME -f"
echo "  Disable service:  sudo systemctl disable $SERVICE_NAME"
echo ""
echo "The service will now start automatically on boot."
echo "To start it now, run: sudo systemctl start $SERVICE_NAME"
