# Quick Start Guide - Raspberry Pi

This guide will get you up and running with Mouse Odometer on your Raspberry Pi in just a few minutes.

## Prerequisites
- Raspberry Pi 3B+ or newer
- Raspbian OS (Bullseye or newer)
- USB mouse
- Internet connection

## 1. Download the Project
```bash
git clone <repository-url>
cd MouseOdometer
```

## 2. Run the Setup
```bash
chmod +x setup_pi.sh
./setup_pi.sh
```

This will:
- Update your system packages
- Install required dependencies
- Create a virtual environment
- Install Python packages optimized for Pi

## 3. Run the Mouse Odometer
```bash
chmod +x run_pi.sh
./run_pi.sh
```

## 4. Check System Status (Optional)
```bash
python3 config_pi.py
```

## Troubleshooting

### If setup fails:
```bash
# Update system first
sudo apt update && sudo apt upgrade -y

# Install build tools
sudo apt install -y build-essential python3-dev

# Try again
./setup_pi.sh
```

### If mouse not detected:
```bash
# Check USB devices
lsusb

# Add user to input group
sudo usermod -a -G input $USER

# Reboot
sudo reboot
```

### If performance is slow:
1. Close unnecessary applications
2. Consider overclocking: `sudo raspi-config`
3. Use a faster SD card (Class 10+)

## Usage Tips for Pi

1. **Lower DPI**: Use 400-800 DPI for better performance
2. **Screen DPI**: Use 96 DPI for standard displays
3. **Close Apps**: Close browser and other heavy applications
4. **SSH**: You can run this over SSH for headless operation

## Example Session
```bash
# Start the odometer
./run_pi.sh

# You'll see prompts for:
# - Mouse DPI (try 800 for Pi)
# - Screen DPI (try 96)

# Move your mouse and watch the real-time tracking!
# Press Ctrl+C to stop and see final results
```

## Performance Optimization

For best performance on Pi:
```bash
# Disable unnecessary services
sudo systemctl disable bluetooth
sudo systemctl disable hciuart

# Increase GPU memory (if using desktop)
sudo raspi-config
# Navigate to Advanced Options > Memory Split > 16

# Reboot to apply changes
sudo reboot
```

That's it! Your Mouse Odometer is now running on your Raspberry Pi.
