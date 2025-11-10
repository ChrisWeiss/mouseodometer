#!/bin/bash
# Uninstall Mouse Odometer systemd service
#
# Copyright (c) 2025 Mouse Odometer Project
# MIT License - see LICENSE file for details

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}Mouse Odometer Service Uninstaller${NC}"
echo "===================================="

SERVICE_NAME="mouse-odometer"

# Check if service is running
if systemctl is-active --quiet "$SERVICE_NAME"; then
    echo "Stopping service..."
    sudo systemctl stop "$SERVICE_NAME"
fi

# Disable the service
echo "Disabling service..."
sudo systemctl disable "$SERVICE_NAME"

# Remove service file
echo "Removing service file..."
sudo rm -f "/etc/systemd/system/$SERVICE_NAME.service"

# Reload systemd daemon
echo "Reloading systemd daemon..."
sudo systemctl daemon-reload

echo ""
echo -e "${GREEN}Service uninstalled successfully!${NC}"
echo "The Mouse Odometer service has been removed and will no longer start on boot."
