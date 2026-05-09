#!/usr/bin/env python3
"""
Unified Mouse Odometer with Motion-Activated LCD Display
Reads all configuration from config.ini

Copyright (c) 2025 Mouse Odometer Project
MIT License - see LICENSE file for details
"""

import time
import math
import json
import sys
import os
import errno
import configparser
from typing import List, Dict, Any

# Headless Pi: use evdev/raw only
try:
    import evdev
except Exception:
    evdev = None

try:
    import paho.mqtt.client as mqtt
except Exception:
    mqtt = None

# Import our odometer LCD
try:
    from odometer_lcd import OdometerLCD
    LCD_AVAILABLE = True
except Exception:
    LCD_AVAILABLE = False
    print("⚠️ Odometer LCD not available - running without display")


class MouseOdometer:
    """Unified mouse odometer with motion-activated LCD display."""
    
    def __init__(self, config_file: str = "config.ini"):
        """
        Initialize the mouse odometer with configuration from file.
        
        Args:
            config_file: Path to configuration file
        """
        self.config = self._load_config(config_file)
        self.is_running = False
        
        # Persistence settings
        self.persistence_file = self.config.get("persistence", {}).get("file", "odometer_state.json")
        self.persistence_enabled = self.config.get("persistence", {}).get("enabled", True)
        self.save_interval = self.config.get("persistence", {}).get("save_interval", 10.0)  # Save every 10 seconds
        self.last_save_time = time.time()
        
        # Mouse tracking
        self.total_x_movement = 0.0
        self.total_y_movement = 0.0
        self.total_distance_pixels = 0.0
        self.total_distance_inches = 0.0
        self.start_time = time.time()
        self.last_move_time = None
        
        # Load persisted odometer value
        if self.persistence_enabled:
            self._load_odometer_state()
        
        # Speed tracking
        self.current_speed_pixels_per_sec = 0.0
        self.current_speed_inches_per_sec = 0.0
        self.max_speed_pixels_per_sec = 0.0
        self.max_speed_inches_per_sec = 0.0
        
        # Session tracking
        self.session_start_time = time.time()
        self.session_distance_inches = 0.0
        
        # Conversion factors
        dpi = self.config["mouse"]["dpi"]
        cal = float(self.config["mouse"].get("calibration_scale", 1.0))
        if dpi <= 0 or cal <= 0:
            raise ValueError("mouse.dpi and mouse.calibration_scale must be positive")
        self.inches_per_pixel = cal / float(dpi)
        
        # Display settings
        self.last_display_update = 0
        self.last_terminal_update = 0
        
        # Initialize components
        self._init_mqtt()
        self._init_lcd()
    
    def _load_config(self, config_file: str) -> Dict[str, Any]:
        """Load configuration from INI file."""
        try:
            config = configparser.ConfigParser()
            config.read(config_file)
            
            # Convert INI to nested dict structure
            result = {}
            
            # Mouse section
            if config.has_section('mouse'):
                result['mouse'] = {
                    'dpi': config.getint('mouse', 'dpi', fallback=1000),
                    'calibration_scale': config.getfloat('mouse', 'calibration_scale', fallback=1.0),
                    'track_axis': config.get('mouse', 'track_axis', fallback='both'),
                    'device': config.get('mouse', 'device', fallback=None) if config.get('mouse', 'device', fallback=None) != 'null' else None
                }
            
            # Display section
            if config.has_section('display'):
                result['display'] = {
                    'enabled': config.getboolean('display', 'enabled', fallback=True),
                    'update_interval': config.getfloat('display', 'update_interval', fallback=0.05),
                    'motion_timeout': config.getfloat('display', 'motion_timeout', fallback=5.0),
                    'format': {}
                }
                # Display format subsection
                if config.has_section('display.format'):
                    result['display']['format'] = {
                        'velocity_precision': config.getint('display.format', 'velocity_precision', fallback=2),
                        'distance_round': config.getboolean('display.format', 'distance_round', fallback=True)
                    }
                else:
                    result['display']['format'] = {
                        'velocity_precision': 2,
                        'distance_round': True
                    }
            
            # Terminal section
            if config.has_section('terminal'):
                result['terminal'] = {
                    'enabled': config.getboolean('terminal', 'enabled', fallback=True),
                    'update_interval': config.getfloat('terminal', 'update_interval', fallback=0.1)
                }
            
            # MQTT section
            if config.has_section('mqtt'):
                result['mqtt'] = {
                    'enabled': config.getboolean('mqtt', 'enabled', fallback=False),
                    'broker': config.get('mqtt', 'broker', fallback='localhost'),
                    'port': config.getint('mqtt', 'port', fallback=1883),
                    'username': config.get('mqtt', 'username', fallback=None) if config.get('mqtt', 'username', fallback=None) != 'null' else None,
                    'password': config.get('mqtt', 'password', fallback=None) if config.get('mqtt', 'password', fallback=None) != 'null' else None,
                    'topic': config.get('mqtt', 'topic', fallback='mouseodometer/distance'),
                    'qos': config.getint('mqtt', 'qos', fallback=0),
                    'retain': config.getboolean('mqtt', 'retain', fallback=False),
                    'report_interval': config.getfloat('mqtt', 'report_interval', fallback=1.0)
                }
            
            # Performance section
            if config.has_section('performance'):
                result['performance'] = {
                    'main_loop_delay': config.getfloat('performance', 'main_loop_delay', fallback=0.001),
                    'display_fps': config.getint('performance', 'display_fps', fallback=20),
                    'lcd_fps': config.getint('performance', 'lcd_fps', fallback=20)
                }
            
            # Persistence section
            if config.has_section('persistence'):
                result['persistence'] = {
                    'enabled': config.getboolean('persistence', 'enabled', fallback=True),
                    'file': config.get('persistence', 'file', fallback='odometer_state.json'),
                    'save_interval': config.getfloat('persistence', 'save_interval', fallback=10.0),
                    'mqtt_fallback': config.getboolean('persistence', 'mqtt_fallback', fallback=False)
                }
            
            # Ensure all required sections exist with defaults
            if 'mouse' not in result:
                result['mouse'] = {"dpi": 1000, "calibration_scale": 1.0, "track_axis": "both", "device": None}
            if 'display' not in result:
                result['display'] = {"enabled": True, "update_interval": 0.05, "motion_timeout": 5.0, "format": {"velocity_precision": 2, "distance_round": True}}
            if 'terminal' not in result:
                result['terminal'] = {"enabled": True, "update_interval": 0.1}
            if 'mqtt' not in result:
                result['mqtt'] = {"enabled": False}
            if 'performance' not in result:
                result['performance'] = {"main_loop_delay": 0.001, "display_fps": 20, "lcd_fps": 20}
            if 'persistence' not in result:
                result['persistence'] = {"enabled": True, "file": "odometer_state.json", "save_interval": 10.0, "mqtt_fallback": False}
            
            print(f"✅ Configuration loaded from {config_file}")
            return result
        except Exception as e:
            print(f"❌ Failed to load config: {e}")
            import traceback
            traceback.print_exc()
            # Return default config
            return {
                "mouse": {"dpi": 1000, "calibration_scale": 1.0, "track_axis": "both", "device": None},
                "display": {"enabled": True, "update_interval": 0.05, "motion_timeout": 5.0, "format": {"velocity_precision": 2, "distance_round": True}},
                "terminal": {"enabled": True, "update_interval": 0.1},
                "mqtt": {"enabled": False},
                "performance": {"main_loop_delay": 0.001, "display_fps": 20, "lcd_fps": 20},
                "persistence": {"enabled": True, "file": "odometer_state.json", "save_interval": 10.0, "mqtt_fallback": False}
            }
    
    def _init_mqtt(self):
        """Initialize MQTT reporting."""
        self.mqtt_reporter = None
        if (self.config["mqtt"]["enabled"] and mqtt):
            try:
                self.mqtt_reporter = MQTTReporter(self.config["mqtt"])
                self.mqtt_reporter.connect()
            except Exception as e:
                print(f"⚠️ MQTT initialization failed: {e}")
                self.mqtt_reporter = None
    
    def _init_lcd(self):
        """Initialize LCD display."""
        self.lcd = None
        if (LCD_AVAILABLE and self.config["display"]["enabled"]):
            try:
                self.lcd = OdometerLCD()
                if self.lcd.is_enabled():
                    self.lcd.set_motion_timeout(self.config["display"]["motion_timeout"])
                    update_interval = 1.0 / self.config["performance"]["lcd_fps"]
                    self.lcd.start_auto_update(self._get_lcd_data, update_interval)
                    print("✅ LCD display enabled")
                else:
                    print("⚠️ LCD display not available")
            except Exception as e:
                print(f"⚠️ LCD initialization failed: {e}")
                self.lcd = None
    
    def _get_lcd_data(self):
        """Get data for LCD display."""
        mqtt_connected = False
        if self.mqtt_reporter:
            mqtt_connected = self.mqtt_reporter.connected
        
        return (
            self.current_speed_inches_per_sec,
            self.total_distance_inches,
            self.max_speed_inches_per_sec,
            mqtt_connected
        )
    
    def process_movement(self, dx: int, dy: int) -> None:
        """Handle mouse movement deltas."""
        if not self.is_running:
            return

        # Filter by axis if specified
        track_axis = self.config["mouse"]["track_axis"]
        if track_axis == "x":
            dy = 0
        elif track_axis == "y":
            dx = 0

        current_time = time.time()
        dt = 0.0 if self.last_move_time is None else (current_time - self.last_move_time)
        self.last_move_time = current_time

        self.total_x_movement += abs(dx)
        self.total_y_movement += abs(dy)
        
        distance = math.sqrt(dx*dx + dy*dy)
        self.total_distance_pixels += distance
        self.total_distance_inches += distance * self.inches_per_pixel
        self.session_distance_inches += distance * self.inches_per_pixel
        
        if dt > 0:
            self.current_speed_pixels_per_sec = distance / dt
            self.current_speed_inches_per_sec = self.current_speed_pixels_per_sec * self.inches_per_pixel
            
            if self.current_speed_pixels_per_sec > self.max_speed_pixels_per_sec:
                self.max_speed_pixels_per_sec = self.current_speed_pixels_per_sec
                self.max_speed_inches_per_sec = self.current_speed_inches_per_sec
        
        # Update displays
        self._update_displays(current_time)
        
        # Save odometer state periodically
        if self.persistence_enabled and current_time - self.last_save_time >= self.save_interval:
            self._save_odometer_state()
            self.last_save_time = current_time
    
    def _update_displays(self, current_time: float):
        """Update LCD and terminal displays."""
        # Update LCD display
        if (self.lcd and 
            current_time - self.last_display_update >= self.config["display"]["update_interval"]):
            self.last_display_update = current_time
        
        # Update terminal display
        if (self.config["terminal"]["enabled"] and 
            current_time - self.last_terminal_update >= self.config["terminal"]["update_interval"]):
            self._print_terminal_status()
            self.last_terminal_update = current_time
        
        # Update MQTT
        if (self.mqtt_reporter and 
            current_time - self.last_mqtt_update >= self.config["mqtt"]["report_interval"]):
            self._report_mqtt()
            self.last_mqtt_update = current_time
    
    def _print_terminal_status(self):
        """Print current status to terminal."""
        elapsed_time = time.time() - self.start_time
        track_axis = self.config["mouse"]["track_axis"]

        axis_info = ""
        if track_axis == "x":
            axis_info = f"X: {self.total_x_movement:.1f}px"
        elif track_axis == "y":
            axis_info = f"Y: {self.total_y_movement:.1f}px"
        else:
            axis_info = f"X: {self.total_x_movement:.1f}px, Y: {self.total_y_movement:.1f}px"

        status_line = (f"Mouse Odometer - {axis_info}, "
                      f"Total: {self.total_distance_pixels:.1f}px "
                      f"({self.total_distance_inches:.2f}\"), "
                      f"Speed: {self.current_speed_pixels_per_sec:.1f}px/s "
                      f"({self.current_speed_inches_per_sec:.2f}\"/s), "
                      f"Time: {elapsed_time:.1f}s")

        print(f"\r{status_line}", end="", flush=True)
    
    def _report_mqtt(self):
        """Report data to MQTT."""
        if not self.mqtt_reporter:
            return
        
        elapsed_time = time.time() - self.start_time
        self.mqtt_reporter.report_distance(
            self.total_distance_pixels,
            self.total_distance_inches,
            self.total_x_movement,
            self.total_y_movement,
            elapsed_time
        )
    
    def start(self) -> None:
        """Start tracking mouse movement."""
        self.is_running = True
        self.start_time = time.time()
        self.session_start_time = time.time()
        self.session_distance_inches = 0.0
        self.last_mqtt_update = time.time()
        
        if self.lcd:
            self.lcd.display_message("Mouse Odometer", "Starting...", force_backlight=True)
            time.sleep(0.1)
            self.lcd.display_message("Mouse Odometer", "Ready!")
            time.sleep(0.1)
        
        print("Mouse Odometer started. Press Ctrl+C to stop.")
    
    def stop(self) -> None:
        """Stop tracking mouse movement."""
        self.is_running = False
        
        if self.lcd:
            self.lcd.display_message("Mouse Odometer", "Stopped", force_backlight=True)
            time.sleep(0.5)
            self.lcd.cleanup()
        
        if self.mqtt_reporter:
            self.mqtt_reporter.disconnect()
        
        # Save final odometer state on shutdown
        if self.persistence_enabled:
            self._save_odometer_state()
        
        print(f"\nMouse Odometer stopped.")
    
    def run_evdev_loop(self) -> None:
        """Run the evdev event loop."""
        if not evdev:
            print("evdev not available; install 'evdev' to use evdev mode")
            self.stop()
            return

        # Find mouse devices
        devices = self._find_mouse_devices()
        if not devices:
            print("No mouse devices found.")
            self.stop()
            return

        if not self._check_permissions(devices):
            print("Permission denied accessing mouse devices.")
            print("Run: sudo usermod -a -G input $USER")
            self.stop()
            return

        # Setup devices
        event_devices, raw_devices = self._setup_devices(devices)
        
        if not event_devices and not raw_devices:
            print("No accessible mouse devices found.")
            self.stop()
            return

        print("Using evdev mode. Move the mouse.")
        
        try:
            while self.is_running:
                # Process evdev events
                for path, dev in event_devices:
                    try:
                        for event in dev.read():
                            if event.type == evdev.ecodes.EV_REL:
                                if event.code == evdev.ecodes.REL_X:
                                    self.process_movement(event.value, 0)
                                elif event.code == evdev.ecodes.REL_Y:
                                    self.process_movement(0, event.value)
                    except Exception:
                        pass
                
                # Process raw mouse data
                for path, fd in raw_devices:
                    try:
                        data = os.read(fd, 8)
                        if len(data) >= 3:
                            dx = data[1]
                            dy = data[2]
                            if dx >= 128:
                                dx -= 256
                            if dy >= 128:
                                dy -= 256
                            if dx != 0 or dy != 0:
                                self.process_movement(dx, dy)
                    except OSError as e:
                        if e.errno not in (errno.EAGAIN, errno.EWOULDBLOCK):
                            pass
                    except Exception:
                        pass
                
                # Main loop delay
                time.sleep(self.config["performance"]["main_loop_delay"])
                
        except KeyboardInterrupt:
            self.stop()
        finally:
            # Cleanup
            for _, fd in raw_devices:
                try:
                    os.close(fd)
                except Exception:
                    pass

    def _find_mouse_devices(self) -> List[str]:
        """Find available mouse input devices."""
        devices = []
        try:
            for item in os.listdir('/dev/input'):
                if item.startswith('event') or item == 'mice':
                    devices.append(f'/dev/input/{item}')
        except Exception:
            pass
        return devices

    def _check_permissions(self, devices: List[str]) -> bool:
        """Check if we can access mouse devices."""
        for device in devices:
            try:
                if device.endswith('mice'):
                    fd = os.open(device, os.O_RDONLY | os.O_NONBLOCK)
                    os.close(fd)
                else:
                    dev = evdev.InputDevice(device)
            except Exception as e:
                print(f"Permission check failed for {device}: {e}")
                return False
        return True

    def _setup_devices(self, devices: List[str]):
        """Setup mouse devices for reading."""
        event_devices = []
        raw_devices = []
        
        target_device = self.config["mouse"]["device"]
        
        for path in devices:
            if target_device and path != target_device:
                continue
                
            if path.endswith('mice'):
                try:
                    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
                    raw_devices.append((path, fd))
                except Exception:
                    pass
            else:
                try:
                    dev = evdev.InputDevice(path)
                    dev.set_nonblocking(True)
                    event_devices.append((path, dev))
                except Exception:
                    pass
        
        return event_devices, raw_devices

    def get_stats(self) -> Dict[str, Any]:
        """Get current statistics."""
        elapsed_time = time.time() - self.start_time
        session_time = time.time() - self.session_start_time
        
        return {
            'total_distance_pixels': self.total_distance_pixels,
            'total_distance_inches': self.total_distance_inches,
            'session_distance_inches': self.session_distance_inches,
            'current_speed_inches_per_sec': self.current_speed_inches_per_sec,
            'max_speed_inches_per_sec': self.max_speed_inches_per_sec,
            'elapsed_time': elapsed_time,
            'session_time': session_time,
            'dpi': self.config["mouse"]["dpi"]
        }
    
    def _load_odometer_state(self):
        """Load persisted odometer state from file or MQTT."""
        # Try loading from local file first
        if os.path.exists(self.persistence_file):
            try:
                with open(self.persistence_file, 'r') as f:
                    state = json.load(f)
                    self.total_distance_inches = state.get('total_distance_inches', 0.0)
                    self.total_distance_pixels = state.get('total_distance_pixels', 0.0)
                    self.total_x_movement = state.get('total_x_movement', 0.0)
                    self.total_y_movement = state.get('total_y_movement', 0.0)
                    print(f"✅ Loaded odometer state: {self.total_distance_inches:.2f} inches")
                    return
            except Exception as e:
                print(f"⚠️ Failed to load odometer state from file: {e}")
        
        # Try loading from MQTT if enabled and file doesn't exist
        if self.config.get("persistence", {}).get("mqtt_fallback", False) and self.mqtt_reporter:
            try:
                self._load_from_mqtt()
            except Exception as e:
                print(f"⚠️ Failed to load odometer state from MQTT: {e}")
    
    def _load_from_mqtt(self):
        """Attempt to load the last odometer value from MQTT (if retain is enabled)."""
        if not self.mqtt_reporter or not self.mqtt_reporter.connected:
            return
        
        try:
            # Subscribe to the topic to get the last retained message
            topic = self.config["mqtt"].get('topic', 'mouseodometer/distance')
            
            # Create a temporary subscriber to get the last message
            def on_message(client, userdata, msg):
                try:
                    data = json.loads(msg.payload.decode())
                    self.total_distance_inches = data.get('total_inches', 0.0)
                    self.total_distance_pixels = data.get('total_pixels', 0.0)
                    self.total_x_movement = data.get('x_movement', 0.0)
                    self.total_y_movement = data.get('y_movement', 0.0)
                    print(f"✅ Loaded odometer state from MQTT: {self.total_distance_inches:.2f} inches")
                except Exception as e:
                    print(f"⚠️ Failed to parse MQTT message: {e}")
            
            # Subscribe and wait briefly for retained message
            self.mqtt_reporter.client.on_message = on_message
            self.mqtt_reporter.client.subscribe(topic)
            time.sleep(0.5)  # Brief wait for retained message
        except Exception as e:
            print(f"⚠️ MQTT load failed: {e}")
    
    def _save_odometer_state(self):
        """Save current odometer state to file."""
        try:
            state = {
                'total_distance_inches': self.total_distance_inches,
                'total_distance_pixels': self.total_distance_pixels,
                'total_x_movement': self.total_x_movement,
                'total_y_movement': self.total_y_movement,
                'last_updated': time.time()
            }
            
            # Write to temporary file first, then rename (atomic write)
            temp_file = self.persistence_file + ".tmp"
            with open(temp_file, 'w') as f:
                json.dump(state, f, indent=2)
            
            # Atomic rename
            os.replace(temp_file, self.persistence_file)
            
        except Exception as e:
            print(f"⚠️ Failed to save odometer state: {e}")


class MQTTReporter:
    """MQTT reporting for mouse odometer data."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.client = None
        self.connected = False
        
    def connect(self):
        """Connect to MQTT broker."""
        if not mqtt or not self.config.get('enabled', False):
            return
            
        try:
            self.client = mqtt.Client()
            
            # Set credentials if provided
            username = self.config.get('username')
            password = self.config.get('password')
            if username and password:
                self.client.username_pw_set(username, password)
            
            # Set up connection callbacks
            def on_connect(client, userdata, flags, rc):
                if rc == 0:
                    self.connected = True
                    print("✅ MQTT connected")
                else:
                    self.connected = False
                    print(f"❌ MQTT connection failed with code {rc}")
            
            def on_disconnect(client, userdata, rc):
                self.connected = False
                if rc != 0:
                    print(f"⚠️ MQTT unexpected disconnection (rc={rc})")
            
            self.client.on_connect = on_connect
            self.client.on_disconnect = on_disconnect
            
            # Connect to broker (non-blocking)
            self.client.connect(
                self.config.get('broker', 'localhost'),
                self.config.get('port', 1883),
                self.config.get('keepalive', 60)
            )
            
            # Start the network loop to actually establish the connection
            self.client.loop_start()
            
            # Give it a moment to connect
            time.sleep(0.5)
            
        except Exception as e:
            print(f"❌ MQTT connection failed: {e}")
            self.connected = False
    
    def disconnect(self):
        """Disconnect from MQTT broker."""
        if self.client:
            try:
                self.client.loop_stop()
                self.client.disconnect()
                self.connected = False
            except Exception:
                pass
    
    def report_distance(self, total_pixels: float, total_inches: float, 
                       x_movement: float, y_movement: float, elapsed_time: float):
        """Report distance data to MQTT."""
        if not self.connected:
            return
            
        try:
            data = {
                'total_pixels': total_pixels,
                'total_inches': total_inches,
                'x_movement': x_movement,
                'y_movement': y_movement,
                'elapsed_time': elapsed_time,
                'timestamp': time.time()
            }
            
            topic = self.config.get('topic', 'mouseodometer/distance')
            self.client.publish(topic, json.dumps(data))
        except Exception as e:
            print(f"❌ MQTT report failed: {e}")


def run_diagnostics(config_file: str = "config.ini"):
    """Run comprehensive system diagnostics."""
    import subprocess
    import socket
    
    print("=" * 60)
    print("Mouse Odometer Diagnostics")
    print("=" * 60)
    print()
    
    all_ok = True
    
    # Check configuration file
    print("📋 Configuration File")
    if os.path.exists(config_file):
        print(f"   ✅ Found: {config_file}")
        try:
            config = configparser.ConfigParser()
            config.read(config_file)
            print(f"   ✅ Valid INI format")
        except Exception as e:
            print(f"   ❌ Invalid format: {e}")
            all_ok = False
    else:
        print(f"   ❌ Not found: {config_file}")
        print(f"   💡 Copy config.ini.sample to {config_file}")
        all_ok = False
    print()
    
    # Check Python dependencies
    print("🐍 Python Dependencies")
    deps = {
        'evdev': 'evdev',
        'paho-mqtt': 'paho.mqtt.client',
        'RPi.GPIO': 'RPi.GPIO',
        'adafruit_character_lcd': 'adafruit_character_lcd.character_lcd_rgb_i2c'
    }
    for name, module in deps.items():
        try:
            __import__(module)
            print(f"   ✅ {name} available")
        except ImportError:
            print(f"   ⚠️  {name} not available (optional)")
    print()
    
    # Check mouse device access
    print("🖱️  Mouse Device Access")
    try:
        if evdev:
            devices = [evdev.InputDevice(path) for path in evdev.list_devices()]
            mouse_devices = [d for d in devices if 'mouse' in d.name.lower() or 'Mouse' in d.name]
            if mouse_devices:
                print(f"   ✅ Found {len(mouse_devices)} mouse device(s):")
                for dev in mouse_devices[:3]:  # Show first 3
                    print(f"      - {dev.path}: {dev.name}")
            else:
                print("   ⚠️  No mouse devices detected")
        else:
            print("   ❌ evdev library not available")
            all_ok = False
        
        # Check input group membership
        import grp
        import pwd
        try:
            input_group = grp.getgrnam('input')
            current_user = pwd.getpwuid(os.getuid())
            # Check if user is in input group
            user_in_group = (current_user.pw_name in input_group.gr_mem or 
                           os.getgid() == input_group.gr_gid)
            if user_in_group:
                print("   ✅ User in 'input' group")
            else:
                print("   ⚠️  User not in 'input' group")
                print("   💡 Run: sudo usermod -a -G input $USER")
        except (KeyError, OSError):
            print("   ⚠️  Could not check 'input' group membership")
    except Exception as e:
        print(f"   ❌ Error checking devices: {e}")
        all_ok = False
    print()
    
    # Check LCD availability
    print("📺 LCD Display")
    if LCD_AVAILABLE:
        print("   ✅ LCD module available")
        try:
            from odometer_lcd import OdometerLCD
            lcd = OdometerLCD()
            if lcd.is_enabled():
                print("   ✅ LCD hardware detected")
            else:
                print("   ⚠️  LCD hardware not detected")
        except Exception as e:
            print(f"   ⚠️  LCD initialization error: {e}")
    else:
        print("   ⚠️  LCD module not available")
    print()
    
    # Check MQTT if configured
    print("📡 MQTT Status")
    try:
        config = configparser.ConfigParser()
        config.read(config_file)
        
        if config.has_section('mqtt'):
            mqtt_enabled = config.getboolean('mqtt', 'enabled', fallback=False)
            if mqtt_enabled:
                print("   ✅ MQTT enabled in configuration")
                
                # Check MQTT service
                try:
                    result = subprocess.run(['systemctl', 'is-active', 'mosquitto'], 
                                          capture_output=True, text=True, timeout=2)
                    if result.returncode == 0 and result.stdout.strip() == 'active':
                        print("   ✅ MQTT service (mosquitto) running")
                    else:
                        print("   ❌ MQTT service (mosquitto) not running")
                        print("   💡 Start with: sudo systemctl start mosquitto")
                        all_ok = False
                except (subprocess.TimeoutExpired, FileNotFoundError, Exception):
                    print("   ⚠️  Could not check MQTT service status")
                
                # Check MQTT port
                broker = config.get('mqtt', 'broker', fallback='localhost')
                port = config.getint('mqtt', 'port', fallback=1883)
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(2)
                    result = sock.connect_ex((broker, port))
                    sock.close()
                    if result == 0:
                        print(f"   ✅ MQTT port {port} accessible on {broker}")
                    else:
                        print(f"   ❌ MQTT port {port} not accessible on {broker}")
                        all_ok = False
                except Exception as e:
                    print(f"   ❌ Error checking MQTT port: {e}")
                    all_ok = False
                
                # Check MQTT library
                if mqtt:
                    print("   ✅ MQTT library (paho-mqtt) available")
                    
                    # Test connection
                    try:
                        client = mqtt.Client()
                        connected = False
                        
                        def on_connect(client, userdata, flags, rc):
                            nonlocal connected
                            connected = (rc == 0)
                        
                        client.on_connect = on_connect
                        username = config.get('mqtt', 'username', fallback=None)
                        password = config.get('mqtt', 'password', fallback=None)
                        if username and username != 'null':
                            client.username_pw_set(username, password if password != 'null' else None)
                        
                        client.connect(broker, port, 5)
                        client.loop_start()
                        time.sleep(1)
                        client.loop_stop()
                        client.disconnect()
                        
                        if connected:
                            print("   ✅ MQTT connection test successful")
                        else:
                            print("   ❌ MQTT connection test failed")
                            all_ok = False
                    except Exception as e:
                        print(f"   ❌ MQTT connection test error: {e}")
                        all_ok = False
                else:
                    print("   ❌ MQTT library (paho-mqtt) not available")
                    print("   💡 Install with: pip3 install paho-mqtt")
                    all_ok = False
                
                # Show MQTT config
                print(f"   📋 Broker: {broker}:{port}")
                print(f"   📋 Topic: {config.get('mqtt', 'topic', fallback='mouseodometer/distance')}")
            else:
                print("   ℹ️  MQTT disabled in configuration")
        else:
            print("   ℹ️  No MQTT configuration found")
    except Exception as e:
        print(f"   ❌ Error checking MQTT: {e}")
        all_ok = False
    print()
    
    # Check persistence
    print("💾 Persistence")
    try:
        config = configparser.ConfigParser()
        config.read(config_file)
        if config.has_section('persistence'):
            persistence_enabled = config.getboolean('persistence', 'enabled', fallback=True)
            persistence_file = config.get('persistence', 'file', fallback='odometer_state.json')
            if persistence_enabled:
                print(f"   ✅ Persistence enabled (file: {persistence_file})")
                if os.path.exists(persistence_file):
                    try:
                        with open(persistence_file, 'r') as f:
                            state = json.load(f)
                            if 'total_distance_inches' in state:
                                print(f"   ✅ State file exists (distance: {state.get('total_distance_inches', 0):.2f} in)")
                    except Exception as e:
                        print(f"   ⚠️  State file exists but invalid: {e}")
            else:
                print("   ℹ️  Persistence disabled")
        else:
            print("   ℹ️  No persistence configuration")
    except Exception as e:
        print(f"   ⚠️  Error checking persistence: {e}")
    print()
    
    # Summary
    print("=" * 60)
    print("SUMMARY")
    print("=" * 60)
    if all_ok:
        print("🎉 System Status: READY")
        print("   All critical components are operational")
    else:
        print("⚠️  System Status: ISSUES DETECTED")
        print("   Review the diagnostics above and fix any issues")
    print()
    
    return 0 if all_ok else 1


def main():
    """Main function for unified mouse odometer."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Unified Mouse Odometer with Motion-Activated LCD')
    parser.add_argument('--config', default='config.ini', help='Configuration file path')
    parser.add_argument('--no-lcd', action='store_true', help='Disable LCD display')
    parser.add_argument('--no-terminal', action='store_true', help='Disable terminal output')
    parser.add_argument('--check', '--diagnose', action='store_true', 
                       help='Run system diagnostics and exit')
    
    args = parser.parse_args()
    
    # Run diagnostics if requested
    if args.check:
        return run_diagnostics(args.config)
    
    # Initialize mouse odometer
    odometer = MouseOdometer(args.config)
    
    # Override config with command line arguments
    if args.no_lcd:
        odometer.config["display"]["enabled"] = False
    if args.no_terminal:
        odometer.config["terminal"]["enabled"] = False
    
    try:
        odometer.start()
        odometer.run_evdev_loop()
    finally:
        odometer.stop()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())