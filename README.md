# Mouse Odometer

A Python application that tracks USB HID mouse movement and calculates the total distance traveled.

**Components:** **`mouse_odometer.py`** is the **Raspberry Pi** unified app (reads `config.ini`, evdev, optional LCD/MQTT). **`mouse_odometer_desktop_pynput.py`** is the **desktop** pynput version (`--calibrate` for click-gated calibration). **`calibrate_dpi.py`** runs **on the Pi** for raw evdev CPI measurement.

## Features

- Real-time mouse movement tracking
- Distance in **counts** (reported movement) and **physical inches/cm** using **mouse CPI/DPI**
- Optional **`calibration_scale`** to correct wheel slip or empirical error without re-measuring CPI
- **Click-gated calibration** (`--calibrate`): hold left button over a known distance, average runs to get scale or effective CPI
- Speed tracking (instantaneous, average, and maximum)
- Movement statistics (X/Y, total distance, speed metrics)
- Clean, real-time display with final summary

## Requirements

- Python 3.7+
- macOS, Linux, Windows, or Raspberry Pi (Raspbian OS)
- USB HID mouse

## Installation

### Option 1: Automated Setup (Recommended)

**For Raspberry Pi (Raspbian OS):**
```bash
# Make setup script executable and run it
chmod +x setup_pi.sh
./setup_pi.sh
```

**Using Make (macOS/Linux):**
```bash
make setup
```

**Using setup scripts:**
```bash
# macOS/Linux
chmod +x setup_venv.sh
./setup_venv.sh

# Windows
setup_venv.bat
```

### Option 2: Manual Setup

1. Clone or download this repository
2. Create a virtual environment:
   ```bash
   python3 -m venv venv
   ```
3. Activate the virtual environment:
   ```bash
   # macOS/Linux
   source venv/bin/activate
   
   # Windows
   venv\Scripts\activate
   ```
4. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Quick Start (Automated)

**For Raspberry Pi (Raspbian OS):**
```bash
# Make run script executable and run it
chmod +x run_pi.sh
./run_pi.sh
```

**Using Make (macOS/Linux):**
```bash
make run
```

**Using run scripts:**
```bash
# macOS/Linux
chmod +x run.sh
./run.sh

# Windows
run.bat
```

### Manual Usage

1. Activate the virtual environment:
   ```bash
   # macOS/Linux
   source venv/bin/activate
   
   # Windows
   venv\Scripts\activate
   ```

2. Run the mouse odometer:
   ```bash
   python mouse_odometer.py
   ```

   Optional: **click-gated calibration** (after granting accessibility / input permissions):

   ```bash
   python mouse_odometer.py --calibrate
   ```

3. Deactivate the virtual environment when done:
   ```bash
   deactivate
   ```

The application will prompt you for:
- **Mouse CPI/DPI** (counts per inch for your sensor profile; default: 800)
- **calibration_scale** (default: 1.0) — multiply physical inches; use after `--calibrate` or for wheel tuning

Then start moving your mouse to see real-time tracking. Press `Ctrl+C` to stop and see final results.

**Note:** Calibrate on the **same OS/machine** you use for tracking (pointer acceleration differs between Mac and Linux).

## Example Output

```
Mouse Odometer - X: 1234.5px, Y: 567.8px, Total: 1356.2px (14.13"), Speed: 45.2px/s (0.47"/s), Time: 45.2s
```

## How It Works

1. **Mouse input**: Uses the `pynput` library to capture mouse movement (cursor deltas on desktop OSes).
2. **Distance in counts**: Euclidean step length: `distance = √(dx² + dy²)` per event.
3. **Speed**: `distance / time_delta` between movements.
4. **Physical distance**: `inches = distance_counts × (calibration_scale / CPI)` where **CPI** is the configured **mouse DPI** (counts per inch).
5. **Statistics**: Totals for X/Y, path length, and speed in counts/s and inches/s.

## Technical Details

- **Mouse CPI/DPI**: Counts per inch reported for the active mouse profile (often 400–18000+). This drives the inch conversion, not monitor resolution.
- **calibration_scale**: Multiplier on inches (default 1.0). Use to absorb slip, wrong nominal CPI, or belt vs tabletop differences.
- **Deprecated `screen_dpi`**: Passing `screen_dpi=` to `MouseOdometer` is ignored and emits a `DeprecationWarning`; it was previously mistaken for physical scaling.
- **Distance formula**: Euclidean sum of steps; real-time terminal updates while moving.

## Raspberry Pi / headless note

This repo’s **desktop** script uses **pynput** (cursor motion). A headless Pi deployment often uses **evdev** and a `config.ini` instead; **calibrate there** for authoritative CPI. The math is the same: **inches ∝ counts / effective_CPI**.

## Virtual Environment Management

### Activating the Environment
```bash
# macOS/Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### Deactivating the Environment
```bash
deactivate
```

### Updating Dependencies
```bash
# Activate environment first
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Update requirements
pip install --upgrade -r requirements.txt
```

### Removing the Environment
```bash
# Simply delete the venv directory
rm -rf venv  # macOS/Linux
rmdir /s venv  # Windows
```

## Development

### Available Make Commands
```bash
make help        # Show all available commands
make setup       # Set up virtual environment
make run         # Run the mouse odometer
make install-dev # Install development dependencies
make test        # Run tests
make lint        # Run linting
make format      # Format code
make clean       # Clean up environment and cache files
```

### Development Dependencies
Install additional development tools:
```bash
make install-dev
```

This installs:
- Code formatting (black, isort)
- Linting (flake8)
- Testing (pytest, pytest-cov)
- Documentation (sphinx)

## Raspberry Pi Setup

### Prerequisites
- Raspberry Pi 3B+ or newer (recommended)
- Raspbian OS (Bullseye or newer)
- USB mouse connected
- Internet connection for package installation

### Quick Setup on Raspberry Pi
```bash
# Clone the repository
git clone <repository-url>
cd MouseOdometer

# Run the Pi-specific setup
chmod +x setup_pi.sh
./setup_pi.sh

# Run the mouse odometer
chmod +x run_pi.sh
./run_pi.sh
```

### Pi-Specific Features
- Optimized for ARM architecture
- Includes RPi.GPIO for potential hardware integration
- Performance optimizations for Pi hardware
- Automatic permission setup for mouse access

### Pi Performance Tips
1. **Overclocking**: Consider overclocking your Pi for better performance
   ```bash
   sudo raspi-config
   # Navigate to Advanced Options > Overclock
   ```

2. **Memory Split**: Increase GPU memory split if using desktop
   ```bash
   sudo raspi-config
   # Navigate to Advanced Options > Memory Split
   ```

3. **Disable Unused Services**: Disable unnecessary services to free up resources
   ```bash
   sudo systemctl disable bluetooth
   sudo systemctl disable hciuart
   ```

## Troubleshooting

### Permission Issues (macOS)
If you get permission errors, you may need to grant accessibility permissions to your terminal or Python:

1. Go to System Preferences → Security & Privacy → Privacy → Accessibility
2. Add your terminal application (Terminal, iTerm2, etc.) to the list
3. Restart the application

### Linux Permission Issues
You may need to run with sudo or add your user to the input group:

```bash
sudo python mouse_odometer.py
```

### Virtual Environment Issues
If you encounter issues with the virtual environment:

1. Delete the `venv` directory
2. Re-run the setup script
3. Make sure you're using Python 3.7 or higher

### Raspberry Pi Specific Issues

**Permission Denied for Mouse Access:**
```bash
# Add user to input group
sudo usermod -a -G input $USER

# Logout and login again, or restart
sudo reboot
```

**Package Installation Fails:**
```bash
# Update package lists
sudo apt update && sudo apt upgrade -y

# Install build essentials
sudo apt install -y build-essential python3-dev

# Try installing with pip cache disabled
pip install --no-cache-dir -r requirements-pi.txt
```

**Performance Issues on Pi:**
- Use `requirements-pi.txt` instead of `requirements.txt`
- Consider overclocking (see Pi Performance Tips above)
- Close unnecessary applications
- Use a faster SD card (Class 10 or better)

**Mouse Not Detected:**
```bash
# Check if mouse is detected
lsusb | grep -i mouse

# Check input devices
ls /dev/input/

# Test mouse events
sudo cat /dev/input/mice
```

## License

This project is open source and available under the MIT License.
