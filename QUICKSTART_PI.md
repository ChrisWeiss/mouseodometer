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

## 3. Configure Settings (Optional)
Edit `config.json` to customize:
```json
{
  "mouse_dpi": 800,
  "screen_dpi": 96.0,
  "track_axis": "both",
  "update_interval": 0.1,
  "verbose": false
}
```

- `track_axis`: "x", "y", or "both" (default: "both")
- `mouse_dpi`: Your mouse DPI setting
- `screen_dpi`: Screen DPI for real-world measurements
- `mqtt`: MQTT reporting settings (see below)

### MQTT Configuration
Enable MQTT reporting by setting `"enabled": true` in the mqtt section:
```json
"mqtt": {
  "enabled": true,
  "broker": "mqtt.example.com",
  "port": 1883,
  "username": "your_username",
  "password": "your_password",
  "topic": "mouseodometer/distance",
  "qos": 0,
  "retain": false,
  "report_interval": 5.0
}
```

The app will publish JSON data every `report_interval` seconds with distance metrics.

## 4. Calibrate Distance Tracking

### Calibration Parameters
The mouse odometer uses one key setting for accurate distance measurement:

- **`mouse_dpi`**: Your mouse's actual DPI setting (400, 800, 1600, etc.)

### Calibration Methods

#### Method 1: Physical Distance Test
1. **Measure a known distance** (e.g., 10 inches on your desk)
2. **Move your mouse** that exact distance
3. **Check the reported distance** in the output
4. **Adjust `mouse_dpi`** in `config.json` until reported distance matches reality

#### Method 2: DPI Verification
1. **Check your mouse software** (Logitech G HUB, Razer Synapse, etc.)
2. **Verify the DPI setting** matches what's in `config.json`
3. **Test with known distances** to confirm accuracy

#### Method 3: MQTT Monitoring
Monitor real-time distance data via MQTT:
```bash
mosquitto_sub -h hassio.casadelove.com -u mousedometer -P gheriujhgasoikaasohi -t mouseodometer/distance
```

### Calibration Steps
1. **Test current settings**: Run `./run_pi.sh` and move mouse a known distance
2. **Adjust mouse DPI**: If distance is too high/low, modify `mouse_dpi` in `config.json`
3. **Fine-tune**: Use MQTT monitoring to verify accuracy

### Example Calibration
- Place a 6-inch ruler on your desk
- Move mouse exactly 6 inches
- If odometer reports 4 inches → increase `mouse_dpi` from 800 to 1200
- If odometer reports 8 inches → decrease `mouse_dpi` from 800 to 600
- Repeat until accurate

#### Automated Calibration (Recommended)
For precise calibration, use the automated calibration script:
```bash
python3 calibrate_dpi.py
```

This script will:
1. Guide you through 5 measurements of 12-inch movements
2. Calculate the average DPI for each axis
3. Automatically update your `config.json` with the correct DPI
4. Provide detailed measurement statistics

## 5. Run the Mouse Odometer (Headless)
```bash
chmod +x run_pi.sh
./run_pi.sh
```

This runs in headless mode using Linux evdev input (no X required).
If you have multiple mice, specify the device explicitly:
```bash
./run_pi.sh --device /dev/input/event4
```

## 6. Check System Status (Optional)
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

### If mouse not detected or no movement:
```bash
# Check USB devices
lsusb

# Add user to input group
sudo usermod -a -G input $USER

# Reboot
sudo reboot

# Verify events from kernel
sudo apt-get install -y evtest
sudo evtest /dev/input/event4  # move mouse; look for REL_X/REL_Y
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
