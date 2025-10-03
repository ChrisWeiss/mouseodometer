# Changelog

All notable changes to the Mouse Odometer project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- GitHub Actions CI/CD workflow
- Architecture documentation
- Comprehensive development log
- MIT License

### Changed
- Project structure consolidation
- Unified configuration system
- Enhanced documentation

## [1.0.0] - 2024-10-02

### Added
- Initial mouse odometer implementation
- LCD display support with motion activation
- MQTT integration for remote monitoring
- Raspberry Pi headless operation
- Session tracking functionality
- Speed calculation and display
- Multi-axis tracking support (X, Y, both)
- DPI calibration utility
- Comprehensive test suite
- Interactive setup script
- Configuration management system
- Performance optimization
- Error handling and recovery
- Documentation and README files

### Technical Features
- **Mouse Tracking**: Real-time mouse movement tracking using `evdev`
- **Distance Calculation**: Pixel-to-inch conversion based on DPI
- **LCD Display**: 16x2 character LCD with motion-activated backlight
- **MQTT Support**: Optional MQTT reporting for remote monitoring
- **Session Management**: Separate tracking of session vs. total distance
- **Speed Monitoring**: Real-time speed calculation in pixels/second and inches/second
- **Multi-Device Support**: Automatic detection and support for multiple mouse devices
- **Configuration**: JSON-based configuration system
- **Testing**: Comprehensive test suite with categorized tests
- **Setup**: Automated installation and configuration

### Hardware Support
- **Raspberry Pi**: Full support for Raspberry Pi 3B+ and newer
- **LCD Display**: Adafruit 16x2 Character LCD + Keypad
- **Mouse**: USB and wireless mouse support
- **I2C**: I2C communication for LCD display

### Performance
- **Event Processing**: < 1ms latency for mouse events
- **Display Updates**: 20 FPS for LCD, 10 FPS for terminal
- **Memory Usage**: < 20MB peak memory usage
- **CPU Usage**: < 5% on Raspberry Pi 4

### Documentation
- **README.md**: Complete project documentation
- **DEVELOPMENT_LOG.md**: Full development history
- **ARCHITECTURE.md**: Technical architecture documentation
- **Tests README**: Comprehensive test documentation
- **Setup Guide**: Interactive setup instructions

### Configuration Options
- **Mouse Settings**: DPI, axis tracking, device selection
- **Display Settings**: LCD enable/disable, motion timeout, formatting
- **Terminal Settings**: Output control, verbosity, update intervals
- **MQTT Settings**: Broker configuration, credentials, reporting intervals
- **Performance Settings**: Loop delays, refresh rates, optimization

### Testing
- **Hardware Tests**: LCD, buttons, GPIO, I2C communication
- **Device Tests**: Mouse access, permissions, event processing
- **Performance Tests**: Speed optimization, FPS measurement
- **Integration Tests**: Complete system functionality
- **Diagnostic Tests**: Hardware and system diagnostics

### Dependencies
- **Python**: 3.7+ required
- **System**: I2C tools, build tools
- **Python Packages**: evdev, adafruit-blinka, adafruit-circuitpython-charlcd, paho-mqtt

### Installation
- **Automated Setup**: `python3 setup.py`
- **Interactive Config**: `python3 setup.py --config`
- **Manual Install**: Step-by-step installation guide
- **Dependencies**: Automatic dependency installation

### Usage
- **Basic**: `python3 mouse_odometer.py`
- **Custom Config**: `python3 mouse_odometer.py --config my_config.json`
- **No LCD**: `python3 mouse_odometer.py --no-lcd`
- **No Terminal**: `python3 mouse_odometer.py --no-terminal`

### Testing
- **All Tests**: `python3 tests/test_runner.py --all`
- **Category Tests**: `python3 tests/test_runner.py --category hardware`
- **Single Test**: `python3 tests/test_runner.py --test test_lcd.py`
- **Interactive**: `python3 tests/test_runner.py --interactive`

## [0.1.0] - 2024-09-XX (Initial Development)

### Added
- Basic mouse tracking functionality
- Simple distance calculation
- Terminal output display
- Basic configuration system

### Technical Implementation
- **Mouse Input**: Initial `evdev` implementation
- **Distance**: Basic pixel distance calculation
- **Display**: Simple terminal output
- **Config**: Basic JSON configuration

### Limitations
- No LCD display support
- No MQTT integration
- Limited error handling
- Basic configuration options
- No session tracking
- No speed calculation

## Development Notes

### Version History
- **v0.1.0**: Initial development and basic functionality
- **v1.0.0**: Complete feature set with LCD, MQTT, and comprehensive testing

### Breaking Changes
- None in v1.0.0 (first stable release)

### Migration Guide
- No migration needed (first stable release)

### Known Issues
- LCD backlight may not work on some Pi models
- Button detection requires proper GPIO configuration
- MQTT connection may fail with invalid credentials

### Future Plans
- Web interface for remote monitoring
- Database logging for historical data
- Advanced analytics and reporting
- Mobile app integration
- Cloud service integration
- Multi-device support
- Container deployment
- Advanced error handling
- Performance monitoring
- Automated updates

### Contributing
- Fork the repository
- Create a feature branch
- Make your changes
- Test thoroughly
- Submit a pull request

### Support
- Check the troubleshooting section in README.md
- Run diagnostic tests: `python3 tests/test_runner.py --test diagnose_hardware.py`
- Review the development log for similar issues
- Create an issue in the repository
