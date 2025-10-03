# Mouse Odometer Test Scripts

This directory contains various test scripts for the Mouse Odometer project. These scripts are used for debugging, hardware testing, and development purposes.

## Quick Start

### Unified Test Runner (Recommended)
```bash
# Run all tests
python3 test_runner.py --all

# Run specific category
python3 test_runner.py --category hardware

# Run single test
python3 test_runner.py --test test_lcd.py

# Interactive mode
python3 test_runner.py --interactive

# List all tests
python3 test_runner.py --list
```

## Test Runner

The `test_runner.py` script provides a unified interface for running all tests:

### Features
- **Categorized Testing**: Tests organized by hardware, device_access, performance, integration, diagnostics
- **Batch Testing**: Run all tests or specific categories
- **Interactive Mode**: User-friendly test selection
- **Progress Tracking**: Shows test results and success rates
- **Error Reporting**: Detailed error messages for failed tests

### Test Categories
- **hardware**: LCD, buttons, GPIO tests
- **device_access**: Mouse device access and permissions
- **performance**: Speed and FPS optimization tests
- **integration**: Complete system tests
- **diagnostics**: Hardware and system diagnostics

## Test Scripts Overview

### Hardware Testing Scripts

#### LCD Display Tests
- **`test_lcd.py`** - Basic LCD display functionality test
- **`test_lcd_fixed.py`** - Fixed LCD display test with improved scrolling
- **`test_lcd_correct.py`** - Corrected LCD display test
- **`test_motion_lcd.py`** - Motion-activated LCD display test
- **`test_adafruit_lcd.py`** - Adafruit LCD library test
- **`test_integrated_lcd.py`** - Integrated mouse odometer with LCD test

#### Button Testing Scripts
- **`test_buttons.py`** - Basic button detection test
- **`test_buttons_direct.py`** - Direct button hardware test
- **`test_gpio_basic.py`** - Basic GPIO pin testing

#### Hardware Diagnostics
- **`diagnose_hardware.py`** - Comprehensive hardware diagnostics
- **`check_connections.py`** - Connection testing for all GPIO pins

### Mouse Device Testing Scripts

#### Mouse Device Access Tests
- **`test_device_access.py`** - Mouse device access and permissions test
- **`test_specific_device.py`** - Test specific mouse device
- **`simple_mouse_test.py`** - Simplified mouse device test
- **`debug_mouse_movement.py`** - Mouse movement debugging

#### Mouse Odometer Variants
- **`working_mouse_odometer.py`** - Working mouse odometer implementation
- **`fixed_mouse_odometer.py`** - Fixed mouse odometer with device detection
- **`restored_mouse_odometer.py`** - Restored original working mouse odometer
- **`restored_mouse_odometer_no_lcd.py`** - Restored mouse odometer without LCD

### Performance Testing Scripts

#### Speed and FPS Tests
- **`test_fast_scroll.py`** - Ultra-fast text scrolling test
- **`fast_mouse_odometer.py`** - Fast mouse odometer with maximum refresh rate
- **`ultra_fast_mouse_odometer.py`** - Ultra-fast mouse odometer with terminal optimization
- **`max_fps_mouse_odometer.py`** - Maximum FPS mouse odometer with measurement
- **`true_fps_mouse_odometer.py`** - True FPS mouse odometer with event counting
- **`optimized_mouse_odometer.py`** - Optimized mouse odometer without artificial limits

## Usage

### Running Individual Tests

```bash
# Test LCD display
python3 test_runner.py --test test_lcd.py

# Test button detection
python3 test_runner.py --test test_buttons.py

# Test mouse device access
python3 test_runner.py --test test_device_access.py

# Test hardware diagnostics
python3 test_runner.py --test diagnose_hardware.py
```

### Running Mouse Odometer Variants

```bash
# Working mouse odometer
python3 test_runner.py --test working_mouse_odometer.py

# Fast mouse odometer
python3 test_runner.py --test fast_mouse_odometer.py

# True FPS mouse odometer
python3 test_runner.py --test true_fps_mouse_odometer.py
```

## Test Categories

### 1. Hardware Tests
These scripts test the physical hardware components:
- LCD display functionality
- Button detection and GPIO
- I2C communication
- Motion detection

### 2. Device Access Tests
These scripts test mouse device access and permissions:
- Device enumeration
- Permission checking
- Event processing
- Raw device access

### 3. Performance Tests
These scripts test different performance optimizations:
- Display refresh rates
- Mouse event processing
- FPS measurement
- Terminal optimization

### 4. Integration Tests
These scripts test the complete system:
- Mouse odometer with LCD
- Motion-activated display
- Real-time updates
- Error handling

## Troubleshooting

### Common Issues

1. **Permission Denied**
   ```bash
   sudo usermod -a -G input $USER
   # Then logout and login again
   ```

2. **LCD Not Working**
   ```bash
   # Check I2C is enabled
   sudo raspi-config
   # Enable I2C in Interface Options
   ```

3. **Buttons Not Responding**
   ```bash
   # Check GPIO permissions
   sudo usermod -a -G gpio $USER
   ```

### Debugging Steps

1. **Run hardware diagnostics:**
   ```bash
   python3 test_runner.py --test diagnose_hardware.py
   ```

2. **Test individual components:**
   ```bash
   python3 test_runner.py --test test_lcd.py
   python3 test_runner.py --test test_buttons.py
   python3 test_runner.py --test test_device_access.py
   ```

3. **Test mouse odometer variants:**
   ```bash
   python3 test_runner.py --test working_mouse_odometer.py
   ```

4. **Run all tests:**
   ```bash
   python3 test_runner.py --all
   ```

5. **Interactive debugging:**
   ```bash
   python3 test_runner.py --interactive
   ```

## Notes

- Most test scripts require the main project dependencies
- Some tests may require specific hardware (LCD, buttons)
- Performance tests may show different results on different systems
- Always test with the actual hardware configuration you plan to use
