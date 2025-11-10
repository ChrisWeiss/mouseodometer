# Mouse Odometer

A Raspberry Pi-based mouse odometer that tracks mouse movement distance and displays it on an LCD screen with motion-activated backlight.

## Features

- **Mouse Movement Tracking**: Tracks total distance traveled by mouse in pixels and inches
- **LCD Display**: 16x2 character LCD with motion-activated backlight
- **Odometer Display**: Shows current velocity and total distance (rounded to nearest inch)
- **Motion Detection**: LCD backlight turns on when mouse moves, off after timeout
- **Real-time Updates**: Live display updates as you move the mouse
- **DPI Configuration**: Configurable mouse DPI for accurate distance calculation
- **MQTT Integration**: Optional MQTT publishing for home automation integration
- **Persistence**: Saves odometer state across reboots

## Hardware Requirements

- Raspberry Pi (any model)
- Adafruit 16x2 Character LCD + Keypad for Raspberry Pi
- Mouse (USB or wireless)

## Quick Start

### Automated Setup (Recommended)
```bash
# Run unified setup script
python3 setup.py

# Configure settings interactively
python3 setup.py --config

# Test installation
python3 setup.py --test
```

### Auto-Start on Boot (Optional)
```bash
# Install as systemd service for auto-start on boot
./install_service.sh

# Start the service immediately
sudo systemctl start mouse-odometer

# Check service status
sudo systemctl status mouse-odometer

# View live logs
sudo journalctl -u mouse-odometer -f

# Uninstall service (if needed)
./uninstall_service.sh
```

### Manual Installation

#### 1. Clone the Repository
```bash
git clone <repository-url>
cd mouseodometer
```

#### 2. Install Dependencies
```bash
# Install system dependencies
sudo apt update
sudo apt install python3-pip i2c-tools

# Enable I2C
sudo raspi-config
# Navigate to Interface Options > I2C > Enable

# Install Python dependencies
pip3 install --break-system-packages -r requirements-pi.txt
```

#### 3. Configure Permissions
```bash
# Add user to input group for mouse access
sudo usermod -a -G input $USER

# Add user to gpio group for button access (if using buttons)
sudo usermod -a -G gpio $USER

# Logout and login again for group changes to take effect
```

#### 4. Test Hardware
```bash
# Test I2C communication
sudo i2cdetect -y 1

# Test LCD display (if odometer_lcd module is available)
python3 -c "from odometer_lcd import OdometerLCD; print('LCD module OK')"

# Test mouse device access
python3 -c "import evdev; devices = [evdev.InputDevice(path) for path in evdev.list_devices()]; print('Available input devices:', [d.name for d in devices])"
```

## Usage

### Basic Usage
```bash
# Run with default settings from config.ini
python3 mouse_odometer.py

# Run with custom config file
python3 mouse_odometer.py --config my_config.ini

# Run without LCD display
python3 mouse_odometer.py --no-lcd

# Run without terminal output
python3 mouse_odometer.py --no-terminal
```

### Command Line Options
```bash
python3 mouse_odometer.py [options]

Options:
  --config CONFIG       Configuration file path (default: config.ini)
  --no-lcd              Disable LCD display
  --no-terminal         Disable terminal output
  --check, --diagnose   Run system diagnostics and exit
```

## LCD Display Format

The LCD displays two lines:

```
Speed: 12.34 in/s
Dist: 123 in
```

- **Line 1**: Current velocity in inches per second
- **Line 2**: Total distance traveled (rounded to nearest inch)

## Project Structure

```
mouseodometer/
├── README.md                    # This file (complete documentation)
├── LICENSE                      # MIT License
├── requirements-pi.txt          # Python dependencies
├── pyproject.toml               # Python project configuration
├── run_pi.sh                   # Raspberry Pi startup script
├── setup.py                    # Unified setup script
├── install_service.sh          # Install systemd service script
├── uninstall_service.sh        # Uninstall systemd service script
├── mouse-odometer.service      # Systemd service file
├── config.ini                  # Configuration file (create from config.ini.sample)
├── config.ini.sample           # Sample configuration file
├── odometer_state.json         # Odometer state persistence file
├── mouse_odometer.py           # Unified main script
├── odometer_lcd.py            # LCD display module
└── calibrate_dpi.py            # DPI calibration utility
```

## Configuration

### Configuration Setup
```bash
# Interactive configuration setup
python3 setup.py --config

# This will guide you through all configuration options
```

### Configuration File
All settings are stored in `config.ini` (INI format):
- Mouse settings (DPI, axis tracking, device)
- Display settings (LCD, motion timeout, formatting)
- Terminal settings (output, verbosity)
- MQTT settings (broker, credentials, topics)
- Performance settings (refresh rates, delays)
- Persistence settings (state saving)

Copy `config.ini.sample` to `config.ini` and customize as needed.

## Troubleshooting

### Common Issues

1. **Permission Denied Accessing Mouse**
   ```bash
   sudo usermod -a -G input $USER
   # Logout and login again
   ```

2. **LCD Not Working**
   ```bash
   # Check I2C is enabled
   sudo raspi-config
   # Enable I2C in Interface Options
   
   # Check I2C devices
   sudo i2cdetect -y 1
   ```

3. **No Mouse Movement Detected**
   ```bash
   # List available input devices
   python3 -c "import evdev; [print(f'{d.path}: {d.name}') for d in [evdev.InputDevice(p) for p in evdev.list_devices()]]"
   
   # Check if user is in input group
   groups $USER
   
   # Test with specific device path
   python3 mouse_odometer.py --config config.ini
   # Then check config.ini and set device = /dev/input/eventX if needed
   ```

### Debugging

1. **Run comprehensive diagnostics:**
   ```bash
   python3 mouse_odometer.py --check
   ```
   This checks:
   - Configuration file validity
   - Python dependencies
   - Mouse device access and permissions
   - LCD display availability
   - MQTT service, port, library, and connection
   - Persistence configuration and state

2. **Run setup diagnostics:**
   ```bash
   python3 setup.py --test
   ```

3. **Test DPI calibration:**
   ```bash
   python3 calibrate_dpi.py
   ```

4. **Check service logs:**
   ```bash
   sudo journalctl -u mouse-odometer -f
   ```

5. **Check configuration:**
   Review `config.ini` settings to ensure they match your hardware and preferences

## Development

### Project Components
- **Main application**: `mouse_odometer.py` - Core mouse tracking and odometer logic (includes built-in diagnostics with `--check`)
- **LCD display**: `odometer_lcd.py` - LCD display with motion-activated backlight
- **Setup utility**: `setup.py` - Interactive setup and configuration
- **DPI calibration**: `calibrate_dpi.py` - Tool to determine correct mouse DPI

### Adding Features
- LCD display logic: `odometer_lcd.py`
- Mouse tracking logic: `mouse_odometer.py`
- Configuration: Edit `config.ini` or use `setup.py --config`

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

The MIT License is one of the most permissive open source licenses, allowing you to:
- ✅ Use the software for any purpose
- ✅ Modify and distribute the software
- ✅ Use in commercial projects
- ✅ Distribute under different licenses
- ✅ Use in proprietary software

The only requirement is that you include the original copyright notice and license text in any copies or substantial portions of the software.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Support

For issues and questions:
1. Check the troubleshooting section
2. Run `python3 setup.py --test` for diagnostics
3. Check `config.ini` configuration
4. Review service logs: `sudo journalctl -u mouse-odometer -f`
5. Create an issue in the repository
