# Mouse Odometer

A Raspberry Pi-based mouse odometer that tracks mouse movement distance and displays it on an LCD screen with motion-activated backlight.

## Features

- **Mouse Movement Tracking**: Tracks total distance traveled by mouse in pixels and inches
- **LCD Display**: 16x2 character LCD with motion-activated backlight
- **Odometer Display**: Shows current velocity and total distance (rounded to nearest inch)
- **Motion Detection**: LCD backlight turns on when mouse moves, off after timeout
- **Real-time Updates**: Live display updates as you move the mouse
- **DPI Configuration**: Configurable mouse DPI for accurate distance calculation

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

# Test LCD display
python3 tests/test_runner.py --test test_lcd.py

# Test mouse device access
python3 tests/test_runner.py --test test_device_access.py
```

## Usage

### Basic Usage
```bash
# Run with default settings from config.json
python3 mouse_odometer.py

# Run with custom config file
python3 mouse_odometer.py --config my_config.json

# Run without LCD display
python3 mouse_odometer.py --no-lcd

# Run without terminal output
python3 mouse_odometer.py --no-terminal
```

### Command Line Options
```bash
python3 mouse_odometer.py [options]

Options:
  --config CONFIG       Configuration file path (default: config.json)
  --no-lcd              Disable LCD display
  --no-terminal         Disable terminal output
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
├── DEVELOPMENT_LOG.md          # Complete development history
├── requirements-pi.txt          # Python dependencies
├── run_pi.sh                   # Raspberry Pi startup script
├── setup.py                    # Unified setup script
├── config.json                 # Configuration file
├── mouse_odometer.py           # Unified main script
├── odometer_lcd.py            # LCD display module
├── calibrate_dpi.py            # DPI calibration utility
└── tests/                      # Test scripts directory
    ├── README.md               # Test scripts documentation
    ├── test_runner.py          # Unified test runner
    ├── test_lcd.py            # LCD display tests
    ├── test_buttons.py        # Button detection tests
    ├── test_device_access.py  # Mouse device access tests
    └── ...                     # Other test scripts
```

## Configuration

### Configuration Setup
```bash
# Interactive configuration setup
python3 setup.py --config

# This will guide you through all configuration options
```

### Configuration File
All settings are stored in `config.json`:
- Mouse settings (DPI, axis tracking, device)
- Display settings (LCD, motion timeout, formatting)
- Terminal settings (output, verbosity)
- MQTT settings (broker, credentials, topics)
- Performance settings (refresh rates, delays)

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
   # Test mouse device access
   python3 tests/test_device_access.py
   
   # Test specific mouse device
   python3 tests/test_specific_device.py
   ```

### Debugging

1. **Run hardware diagnostics:**
   ```bash
   python3 tests/test_runner.py --test diagnose_hardware.py
   ```

2. **Test individual components:**
   ```bash
   python3 tests/test_runner.py --test test_lcd.py
   python3 tests/test_runner.py --test test_device_access.py
   ```

3. **Run all tests:**
   ```bash
   python3 tests/test_runner.py --all
   ```

4. **Interactive test mode:**
   ```bash
   python3 tests/test_runner.py --interactive
   ```

## Development

### Development History
The complete development process, including all prompts, responses, and decisions, is documented in [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md). This file contains:
- Complete development timeline
- All user prompts and responses
- Technical challenges and solutions
- Key development decisions
- Lessons learned
- Future enhancement ideas

### Test Scripts
All test scripts are located in the `tests/` directory. See `tests/README.md` for detailed information about each test script.

### Adding Features
- LCD display logic: `odometer_lcd.py`
- Mouse tracking logic: `mouse_odometer.py`
- Test scripts: `tests/` directory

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
2. Run the diagnostic tests
3. Check the test scripts for examples
4. Create an issue in the repository
