#!/usr/bin/env python3
"""
Unified Setup Script for Mouse Odometer
Combines system setup, configuration, and diagnostics

Copyright (c) 2025 Mouse Odometer Project
MIT License - see LICENSE file for details
"""

import os
import sys
import configparser
import platform
import subprocess
import getpass
import grp
from typing import Dict, Any, Optional


class MouseOdometerSetup:
    """Unified setup for Mouse Odometer."""
    
    def __init__(self):
        self.is_pi = self._detect_pi()
        self.config_file = "config.ini"
    
    def _detect_pi(self) -> bool:
        """Detect if running on Raspberry Pi."""
        try:
            with open('/proc/cpuinfo', 'r') as f:
                cpuinfo = f.read()
                return 'Raspberry Pi' in cpuinfo or 'BCM' in cpuinfo
        except:
            return False
    
    def run_full_setup(self):
        """Run complete setup process."""
        print("Mouse Odometer Setup")
        print("=" * 50)
        
        # 1. System checks
        self._check_system_requirements()
        
        # 2. Install dependencies
        if self.is_pi:
            self._install_pi_dependencies()
        else:
            self._install_general_dependencies()
        
        # 3. Configure permissions
        self._configure_permissions()
        
        # 4. Setup configuration
        self._setup_configuration()
        
        # 5. Test installation
        self._test_installation()
        
        print("\n✅ Setup complete!")
        print("\nTo run the mouse odometer:")
        print("  python3 mouse_odometer.py")
        print("\nTo configure settings:")
        print("  python3 setup.py --config")
    
    def _check_system_requirements(self):
        """Check system requirements."""
        print("\n1. Checking System Requirements")
        print("-" * 40)
        
        # Check Python version
        version = platform.python_version()
        major, minor = map(int, version.split('.')[:2])
        python_ok = major >= 3 and minor >= 7
        
        print(f"Python Version: {'✓' if python_ok else '✗'} ({version})")
        
        if not python_ok:
            print("❌ Python 3.7+ required")
            sys.exit(1)
        
        # Check if running on Pi
        if self.is_pi:
            print("✓ Running on Raspberry Pi")
        else:
            print("⚠️  Not running on Raspberry Pi (some features may not work)")
        
        # Check mouse detection
        mouse_ok = self._check_mouse_detection()
        print(f"Mouse Detection: {'✓' if mouse_ok else '✗'}")
        
        if not mouse_ok:
            print("⚠️  No mouse detected - connect a USB mouse")
    
    def _check_mouse_detection(self) -> bool:
        """Check if mouse is detected."""
        try:
            # Check USB devices
            result = subprocess.run(['lsusb'], capture_output=True, text=True)
            if 'mouse' in result.stdout.lower():
                return True
            
            # Check input devices
            if os.path.exists('/dev/input'):
                devices = os.listdir('/dev/input')
                return any(item.startswith(('event', 'mouse')) for item in devices)
        except:
            pass
        return False
    
    def _install_pi_dependencies(self):
        """Install dependencies for Raspberry Pi."""
        print("\n2. Installing Raspberry Pi Dependencies")
        print("-" * 40)
        
        # Update system
        print("Updating system packages...")
        subprocess.run(['sudo', 'apt', 'update'], check=True)
        subprocess.run(['sudo', 'apt', 'upgrade', '-y'], check=True)
        
        # Install system packages
        packages = [
            'python3', 'python3-pip', 'python3-dev', 'build-essential',
            'git', 'i2c-tools', 'python3-evdev', 'python3-paho-mqtt',
            'libevdev-dev'
        ]
        
        print("Installing system packages...")
        subprocess.run(['sudo', 'apt', 'install', '-y'] + packages, check=True)
        
        # Install Pi-specific packages
        print("Installing Pi-specific packages...")
        subprocess.run([
            'sudo', 'pip3', 'install', '--break-system-packages', 
            '--no-cache-dir', 'RPi.GPIO==0.7.1'
        ], check=True)
        
        # Install Python dependencies
        print("Installing Python dependencies...")
        subprocess.run([
            'pip3', 'install', '--break-system-packages', 
            '-r', 'requirements-pi.txt'
        ], check=True)
        
        print("✓ Pi dependencies installed")
    
    def _install_general_dependencies(self):
        """Install dependencies for general systems."""
        print("\n2. Installing General Dependencies")
        print("-" * 40)
        
        # Install Python dependencies
        print("Installing Python dependencies...")
        subprocess.run([
            'pip3', 'install', '-r', 'requirements-pi.txt'
        ], check=True)
        
        print("✓ Dependencies installed")
    
    def _configure_permissions(self):
        """Configure user permissions."""
        print("\n3. Configuring Permissions")
        print("-" * 40)
        
        # Check input group
        try:
            input_group = grp.getgrnam('input')
            current_user = getpass.getuser()
            in_input_group = current_user in input_group.gr_mem
        except:
            in_input_group = False
        
        if not in_input_group:
            print("Adding user to input group...")
            subprocess.run(['sudo', 'usermod', '-a', '-G', 'input', current_user], check=True)
            print("✓ User added to input group")
            print("⚠️  Logout and login again for changes to take effect")
        else:
            print("✓ User already in input group")
        
        # Check GPIO group (for Pi)
        if self.is_pi:
            try:
                gpio_group = grp.getgrnam('gpio')
                current_user = getpass.getuser()
                in_gpio_group = current_user in gpio_group.gr_mem
            except:
                in_gpio_group = False
            
            if not in_gpio_group:
                print("Adding user to gpio group...")
                subprocess.run(['sudo', 'usermod', '-a', '-G', 'gpio', current_user], check=True)
                print("✓ User added to gpio group")
            else:
                print("✓ User already in gpio group")
    
    def _setup_configuration(self):
        """Setup configuration file."""
        print("\n4. Setting Up Configuration")
        print("-" * 40)
        
        if os.path.exists(self.config_file):
            print(f"✓ Configuration file {self.config_file} already exists")
            return
        
        # Create default configuration
        config = configparser.ConfigParser()
        
        # Mouse section
        config.add_section('mouse')
        config.set('mouse', 'dpi', '1000')
        config.set('mouse', 'track_axis', 'both')
        config.set('mouse', 'device', 'null')
        
        # Display section
        config.add_section('display')
        config.set('display', 'enabled', 'true')
        config.set('display', 'update_interval', '0.05')
        config.set('display', 'motion_timeout', '5.0')
        
        # Display format subsection
        config.add_section('display.format')
        config.set('display.format', 'velocity_precision', '2')
        config.set('display.format', 'distance_round', 'true')
        
        # Terminal section
        config.add_section('terminal')
        config.set('terminal', 'enabled', 'true')
        config.set('terminal', 'update_interval', '0.1')
        
        # MQTT section
        config.add_section('mqtt')
        config.set('mqtt', 'enabled', 'false')
        config.set('mqtt', 'broker', 'localhost')
        config.set('mqtt', 'port', '1883')
        config.set('mqtt', 'username', 'null')
        config.set('mqtt', 'password', 'null')
        config.set('mqtt', 'topic', 'mouseodometer/distance')
        config.set('mqtt', 'qos', '0')
        config.set('mqtt', 'retain', 'false')
        config.set('mqtt', 'report_interval', '1.0')
        
        # Performance section
        config.add_section('performance')
        config.set('performance', 'main_loop_delay', '0.001')
        config.set('performance', 'display_fps', '20')
        config.set('performance', 'lcd_fps', '20')
        
        # Persistence section
        config.add_section('persistence')
        config.set('persistence', 'enabled', 'true')
        config.set('persistence', 'file', 'odometer_state.json')
        config.set('persistence', 'save_interval', '10.0')
        config.set('persistence', 'mqtt_fallback', 'false')
        
        with open(self.config_file, 'w') as f:
            config.write(f)
        
        print(f"✓ Configuration file {self.config_file} created")
    
    def _test_installation(self):
        """Test the installation."""
        print("\n5. Testing Installation")
        print("-" * 40)
        
        # Test Python imports
        try:
            import evdev
            print("✓ evdev library available")
        except ImportError:
            print("✗ evdev library not available")
        
        try:
            import paho.mqtt.client
            print("✓ MQTT library available")
        except ImportError:
            print("✗ MQTT library not available")
        
        if self.is_pi:
            try:
                import RPi.GPIO
                print("✓ GPIO library available")
            except ImportError:
                print("✗ GPIO library not available")
            
            try:
                import board
                import busio
                import adafruit_character_lcd.character_lcd_rgb_i2c
                print("✓ LCD libraries available")
            except ImportError:
                print("✗ LCD libraries not available")
        
        # Test mouse access
        try:
            devices = [f'/dev/input/{item}' for item in os.listdir('/dev/input') 
                      if item.startswith('event')]
            if devices:
                print(f"✓ Found {len(devices)} input devices")
            else:
                print("✗ No input devices found")
        except Exception as e:
            print(f"✗ Error checking input devices: {e}")
    
    def interactive_config(self):
        """Interactive configuration setup."""
        print("Mouse Odometer Configuration Setup")
        print("=" * 40)
        
        config = {}
        
        # Mouse settings
        print("\n1. Mouse Settings")
        print("-" * 20)
        
        try:
            dpi = int(input("Mouse DPI (default: 1000): ") or "1000")
        except ValueError:
            dpi = 1000
            print("Invalid DPI, using default: 1000")
        
        track_axis = input("Track axis (x/y/both, default: both): ").lower() or "both"
        if track_axis not in ["x", "y", "both"]:
            track_axis = "both"
            print("Invalid axis, using default: both")
        
        device = input("Specific device path (optional, press Enter to skip): ").strip() or None
        
        config["mouse"] = {
            "dpi": dpi,
            "track_axis": track_axis,
            "device": device
        }
        
        # Display settings
        print("\n2. Display Settings")
        print("-" * 20)
        
        lcd_enabled = input("Enable LCD display? (y/n, default: y): ").lower() != "n"
        
        if lcd_enabled:
            try:
                motion_timeout = float(input("Motion timeout in seconds (default: 5.0): ") or "5.0")
            except ValueError:
                motion_timeout = 5.0
                print("Invalid timeout, using default: 5.0")
            
            try:
                update_interval = float(input("Display update interval (default: 0.05): ") or "0.05")
            except ValueError:
                update_interval = 0.05
                print("Invalid interval, using default: 0.05")
        else:
            motion_timeout = 5.0
            update_interval = 0.05
        
        config["display"] = {
            "enabled": lcd_enabled,
            "update_interval": update_interval,
            "motion_timeout": motion_timeout,
            "format": {
                "velocity_precision": 2,
                "distance_round": True
            }
        }
        
        # Terminal settings
        print("\n3. Terminal Settings")
        print("-" * 20)
        
        terminal_enabled = input("Enable terminal output? (y/n, default: y): ").lower() != "n"
        
        if terminal_enabled:
            try:
                terminal_interval = float(input("Terminal update interval (default: 0.1): ") or "0.1")
            except ValueError:
                terminal_interval = 0.1
                print("Invalid interval, using default: 0.1")
        else:
            terminal_interval = 0.1
        
        config["terminal"] = {
            "enabled": terminal_enabled,
            "update_interval": terminal_interval
        }
        
        # MQTT settings
        print("\n4. MQTT Settings")
        print("-" * 20)
        
        mqtt_enabled = input("Enable MQTT reporting? (y/n, default: n): ").lower() == "y"
        
        if mqtt_enabled:
            broker = input("MQTT broker (default: localhost): ") or "localhost"
            
            try:
                port = int(input("MQTT port (default: 1883): ") or "1883")
            except ValueError:
                port = 1883
                print("Invalid port, using default: 1883")
            
            username = input("MQTT username (optional): ").strip() or None
            password = input("MQTT password (optional): ").strip() or None
            
            topic = input("MQTT topic (default: mouseodometer/distance): ") or "mouseodometer/distance"
            
            try:
                report_interval = float(input("MQTT report interval (default: 1.0): ") or "1.0")
            except ValueError:
                report_interval = 1.0
                print("Invalid interval, using default: 1.0")
        else:
            broker = "localhost"
            port = 1883
            username = None
            password = None
            topic = "mouseodometer/distance"
            report_interval = 1.0
        
        config["mqtt"] = {
            "enabled": mqtt_enabled,
            "broker": broker,
            "port": port,
            "username": username,
            "password": password,
            "topic": topic,
            "qos": 0,
            "retain": False,
            "report_interval": report_interval
        }
        
        # Performance settings
        print("\n5. Performance Settings")
        print("-" * 20)
        
        try:
            main_loop_delay = float(input("Main loop delay (default: 0.001): ") or "0.001")
        except ValueError:
            main_loop_delay = 0.001
            print("Invalid delay, using default: 0.001")
        
        try:
            display_fps = int(input("Display FPS (default: 20): ") or "20")
        except ValueError:
            display_fps = 20
            print("Invalid FPS, using default: 20")
        
        try:
            lcd_fps = int(input("LCD FPS (default: 20): ") or "20")
        except ValueError:
            lcd_fps = 20
            print("Invalid FPS, using default: 20")
        
        config["performance"] = {
            "main_loop_delay": main_loop_delay,
            "display_fps": display_fps,
            "lcd_fps": lcd_fps
        }
        
        # Persistence section (add defaults if not in interactive mode)
        if "persistence" not in config:
            config["persistence"] = {
                "enabled": True,
                "file": "odometer_state.json",
                "save_interval": 10.0,
                "mqtt_fallback": False
            }
        
        # Save configuration
        print("\n6. Saving Configuration")
        print("-" * 20)
        
        try:
            # Convert dict to INI format
            ini_config = configparser.ConfigParser()
            
            # Mouse section
            ini_config.add_section('mouse')
            ini_config.set('mouse', 'dpi', str(config['mouse']['dpi']))
            ini_config.set('mouse', 'track_axis', config['mouse']['track_axis'])
            ini_config.set('mouse', 'device', 'null' if config['mouse']['device'] is None else config['mouse']['device'])
            
            # Display section
            ini_config.add_section('display')
            ini_config.set('display', 'enabled', str(config['display']['enabled']).lower())
            ini_config.set('display', 'update_interval', str(config['display']['update_interval']))
            ini_config.set('display', 'motion_timeout', str(config['display']['motion_timeout']))
            
            # Display format subsection
            ini_config.add_section('display.format')
            ini_config.set('display.format', 'velocity_precision', str(config['display']['format']['velocity_precision']))
            ini_config.set('display.format', 'distance_round', str(config['display']['format']['distance_round']).lower())
            
            # Terminal section
            ini_config.add_section('terminal')
            ini_config.set('terminal', 'enabled', str(config['terminal']['enabled']).lower())
            ini_config.set('terminal', 'update_interval', str(config['terminal']['update_interval']))
            
            # MQTT section
            ini_config.add_section('mqtt')
            ini_config.set('mqtt', 'enabled', str(config['mqtt']['enabled']).lower())
            ini_config.set('mqtt', 'broker', config['mqtt']['broker'])
            ini_config.set('mqtt', 'port', str(config['mqtt']['port']))
            ini_config.set('mqtt', 'username', 'null' if config['mqtt']['username'] is None else config['mqtt']['username'])
            ini_config.set('mqtt', 'password', 'null' if config['mqtt']['password'] is None else config['mqtt']['password'])
            ini_config.set('mqtt', 'topic', config['mqtt']['topic'])
            ini_config.set('mqtt', 'qos', str(config['mqtt']['qos']))
            ini_config.set('mqtt', 'retain', str(config['mqtt']['retain']).lower())
            ini_config.set('mqtt', 'report_interval', str(config['mqtt']['report_interval']))
            
            # Performance section
            ini_config.add_section('performance')
            ini_config.set('performance', 'main_loop_delay', str(config['performance']['main_loop_delay']))
            ini_config.set('performance', 'display_fps', str(config['performance']['display_fps']))
            ini_config.set('performance', 'lcd_fps', str(config['performance']['lcd_fps']))
            
            # Persistence section
            ini_config.add_section('persistence')
            ini_config.set('persistence', 'enabled', str(config['persistence']['enabled']).lower())
            ini_config.set('persistence', 'file', config['persistence']['file'])
            ini_config.set('persistence', 'save_interval', str(config['persistence']['save_interval']))
            ini_config.set('persistence', 'mqtt_fallback', str(config['persistence']['mqtt_fallback']).lower())
            
            with open(self.config_file, 'w') as f:
                ini_config.write(f)
            print(f"✅ Configuration saved to {self.config_file}")
        except Exception as e:
            print(f"❌ Failed to save configuration: {e}")
            return False
        
        # Show summary
        print("\nConfiguration Summary:")
        print("=" * 40)
        print(f"Mouse DPI: {config['mouse']['dpi']}")
        print(f"Track Axis: {config['mouse']['track_axis']}")
        print(f"LCD Enabled: {config['display']['enabled']}")
        print(f"Terminal Enabled: {config['terminal']['enabled']}")
        print(f"MQTT Enabled: {config['mqtt']['enabled']}")
        
        return True


def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Mouse Odometer Setup')
    parser.add_argument('--config', action='store_true', help='Run interactive configuration')
    parser.add_argument('--test', action='store_true', help='Test installation only')
    
    args = parser.parse_args()
    
    setup = MouseOdometerSetup()
    
    if args.config:
        setup.interactive_config()
    elif args.test:
        setup._test_installation()
    else:
        setup.run_full_setup()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
