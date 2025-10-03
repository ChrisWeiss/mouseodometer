#!/usr/bin/env python3
"""
Mouse Odometer - Track physical mouse movement distance

A headless Raspberry Pi application that tracks USB HID mouse movement
and calculates the total distance traveled in real-world units.
"""

import time
import math
import json
import sys
import os
import errno
import select
import threading
from typing import Optional, List

# Headless Pi: use evdev/raw only
try:
    import evdev
except Exception:
    evdev = None

try:
    import paho.mqtt.client as mqtt
except Exception:
    mqtt = None


def find_mouse_devices() -> List[str]:
    """Find available mouse input devices."""
    devices = []
    try:
        for item in os.listdir('/dev/input'):
            if item.startswith('event') or item.startswith('mouse') or item == 'mice':
                devices.append(f'/dev/input/{item}')
    except Exception:
        pass
    return devices


def check_permissions(devices: List[str]) -> bool:
    """Check if we can access mouse devices."""
    for device in devices:
        try:
            if device.endswith('mice'):
                os.open(device, os.O_RDONLY | os.O_NONBLOCK)
            else:
                evdev.InputDevice(device)
            return True
        except Exception:
            continue
    return False


class MQTTReporter:
    """Handle MQTT reporting of distance data."""
    
    def __init__(self, config: dict):
        self.config = config
        self.client = None
        self.connected = False
        self.last_report_time = 0.0
        
    def connect(self):
        """Connect to MQTT broker."""
        if not mqtt or not self.config.get('enabled', False):
            return False
            
        try:
            self.client = mqtt.Client()
            if self.config.get('username'):
                self.client.username_pw_set(
                    self.config['username'], 
                    self.config.get('password', '')
                )
            
            self.client.on_connect = self._on_connect
            self.client.on_disconnect = self._on_disconnect
            
            self.client.connect(
                self.config['broker'], 
                self.config.get('port', 1883),
                60
            )
            self.client.loop_start()
            return True
        except Exception as e:
            print(f"MQTT connection failed: {e}")
            return False
    
    def _on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            self.connected = True
            print("MQTT connected")
        else:
            print(f"MQTT connection failed with code {rc}")
    
    def _on_disconnect(self, client, userdata, rc):
        self.connected = False
        print("MQTT disconnected")
    
    def report_distance(self, total_distance_pixels: float, total_distance_inches: float, 
                       x_movement: float, y_movement: float, elapsed_time: float):
        """Report distance data to MQTT if interval has passed."""
        if not self.connected or not self.client:
            return
            
        current_time = time.time()
        if current_time - self.last_report_time < self.config.get('report_interval', 5.0):
            return
            
        self.last_report_time = current_time
        
        data = {
            "timestamp": current_time,
            "total_distance_pixels": round(total_distance_pixels, 1),
            "total_distance_inches": round(total_distance_inches, 2),
            "total_distance_cm": round(total_distance_inches * 2.54, 2),
            "x_movement": round(x_movement, 1),
            "y_movement": round(y_movement, 1),
            "elapsed_time": round(elapsed_time, 1),
            "average_speed_pixels_per_sec": round(total_distance_pixels / elapsed_time if elapsed_time > 0 else 0, 1),
            "average_speed_inches_per_sec": round(total_distance_inches / elapsed_time if elapsed_time > 0 else 0, 2)
        }
        
        try:
            self.client.publish(
                self.config['topic'],
                json.dumps(data),
                qos=self.config.get('qos', 0),
                retain=self.config.get('retain', False)
            )
        except Exception as e:
            print(f"MQTT publish failed: {e}")
    
    def disconnect(self):
        """Disconnect from MQTT broker."""
        if self.client:
            self.client.loop_stop()
            self.client.disconnect()


class MouseOdometer:
    """Track mouse movement and calculate distance traveled."""
    
    def __init__(self, dpi: int = 1000, track_axis: str = "both", mqtt_config: dict = None):
        """
        Initialize the mouse odometer.
        
        Args:
            dpi: Mouse DPI (dots per inch) - default 1000 DPI
            track_axis: Which axis to track - "x", "y", or "both"
            mqtt_config: MQTT configuration dictionary
        """
        self.dpi = dpi
        self.track_axis = track_axis.lower()
        self.total_x_movement = 0.0
        self.total_y_movement = 0.0
        self.total_distance_pixels = 0.0
        self.total_distance_inches = 0.0
        self.start_time = time.time()
        self.last_move_time = None
        self.is_running = False
        
        # Speed tracking
        self.current_speed_pixels_per_sec = 0.0
        self.current_speed_inches_per_sec = 0.0
        self.max_speed_pixels_per_sec = 0.0
        self.max_speed_inches_per_sec = 0.0
        
        # Conversion factors - direct mouse DPI to inches
        self.inches_per_pixel = 1.0 / self.dpi
        
        # MQTT reporting
        self.mqtt_reporter = MQTTReporter(mqtt_config or {})
        if mqtt_config and mqtt_config.get('enabled', False):
            self.mqtt_reporter.connect()
    
    def process_movement(self, dx: int, dy: int) -> None:
        """Handle mouse movement deltas."""
        if not self.is_running:
            return

        # Filter by axis if specified
        if self.track_axis == "x":
            dy = 0
        elif self.track_axis == "y":
            dx = 0

        current_time = time.time()
        dt = 0.0 if self.last_move_time is None else (current_time - self.last_move_time)
        self.last_move_time = current_time

        self.total_x_movement += abs(dx)
        self.total_y_movement += abs(dy)
        
        distance = math.sqrt(dx*dx + dy*dy)
        self.total_distance_pixels += distance
        self.total_distance_inches += distance * self.inches_per_pixel
        
        if dt > 0:
            self.current_speed_pixels_per_sec = distance / dt
            self.current_speed_inches_per_sec = self.current_speed_pixels_per_sec * self.inches_per_pixel
            
            if self.current_speed_pixels_per_sec > self.max_speed_pixels_per_sec:
                self.max_speed_pixels_per_sec = self.current_speed_pixels_per_sec
                self.max_speed_inches_per_sec = self.current_speed_inches_per_sec
        
        self.print_status()
        
        # Report to MQTT if enabled
        if self.mqtt_reporter and self.mqtt_reporter.connected:
            elapsed_time = time.time() - self.start_time
            self.mqtt_reporter.report_distance(
                self.total_distance_pixels,
                self.total_distance_inches,
                self.total_x_movement,
                self.total_y_movement,
                elapsed_time
            )
    
    def print_status(self) -> None:
        """Print current odometer status."""
        elapsed_time = time.time() - self.start_time

        axis_info = ""
        if self.track_axis == "x":
            axis_info = f"X: {self.total_x_movement:.1f}px"
        elif self.track_axis == "y":
            axis_info = f"Y: {self.total_y_movement:.1f}px"
        else:
            axis_info = f"X: {self.total_x_movement:.1f}px, Y: {self.total_y_movement:.1f}px"

        print(f"\rMouse Odometer - {axis_info}, "
              f"Total: {self.total_distance_pixels:.1f}px "
              f"({self.total_distance_inches:.2f}\"), "
              f"Speed: {self.current_speed_pixels_per_sec:.1f}px/s "
              f"({self.current_speed_inches_per_sec:.2f}\"/s), "
              f"Time: {elapsed_time:.1f}s", end="", flush=True)

    def start(self) -> None:
        """Start tracking mouse movement."""
        print("Mouse Odometer Started!")
        print("Move your mouse to see distance tracking.")
        print("Press Ctrl+C to stop and see final results.")
        print("-" * 60)

        self.is_running = True
        self.start_time = time.time()

    def run_evdev_loop(self, device_path: Optional[str] = None) -> None:
        """Run the evdev event loop to capture mouse movements."""
        if not evdev:
            print("evdev not available; install 'evdev' to use --evdev mode")
            self.stop()
            return

        # Find mouse devices
        devices = find_mouse_devices()
        if not devices:
            print("No mouse devices found.")
            self.stop()
            return

        if not check_permissions(devices):
            print("Permission denied accessing mouse devices.")
            print("Run: sudo usermod -a -G input $USER")
            self.stop()
            return

        # Setup devices
        event_devices = []
        raw_devices = []
        
        for path in devices:
            if device_path and path != device_path:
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
                
                time.sleep(0.01)
        except KeyboardInterrupt:
            self.stop()
        finally:
            # Cleanup
            for _, fd in raw_devices:
                try:
                    os.close(fd)
                except Exception:
                    pass

    def stop(self) -> None:
        """Stop tracking and display final results."""
        self.is_running = False
        elapsed_time = time.time() - self.start_time
        
        # Final MQTT report
        if self.mqtt_reporter and self.mqtt_reporter.connected:
            self.mqtt_reporter.report_distance(
                self.total_distance_pixels,
                self.total_distance_inches,
                self.total_x_movement,
                self.total_y_movement,
                elapsed_time
            )
        
        print("\n\n" + "=" * 60)
        print("FINAL RESULTS")
        print("=" * 60)
        print(f"Total X Movement: {self.total_x_movement:.1f} pixels")
        print(f"Total Y Movement: {self.total_y_movement:.1f} pixels")
        print(f"Total Distance: {self.total_distance_pixels:.1f} pixels")
        print(f"Total Distance: {self.total_distance_inches:.2f} inches")
        print(f"Total Distance: {self.total_distance_inches * 2.54:.2f} cm")
        print(f"Tracking Time: {elapsed_time:.1f} seconds")
        
        if elapsed_time > 0:
            avg_speed_pixels = self.total_distance_pixels / elapsed_time
            avg_speed_inches = self.total_distance_inches / elapsed_time
            print(f"Average Speed: {avg_speed_pixels:.1f} pixels/second ({avg_speed_inches:.2f}\"/s)")
        
        print(f"Maximum Speed: {self.max_speed_pixels_per_sec:.1f} pixels/second ({self.max_speed_inches_per_sec:.2f}\"/s)")
        print(f"Current Speed: {self.current_speed_pixels_per_sec:.1f} pixels/second ({self.current_speed_inches_per_sec:.2f}\"/s)")
        print("=" * 60)
        
        # Disconnect MQTT
        if self.mqtt_reporter:
            self.mqtt_reporter.disconnect()

    def reset(self) -> None:
        """Reset all counters."""
        self.total_x_movement = 0.0
        self.total_y_movement = 0.0
        self.total_distance_pixels = 0.0
        self.total_distance_inches = 0.0
        self.start_time = time.time()
        self.last_move_time = None

        # Reset speed tracking
        self.current_speed_pixels_per_sec = 0.0
        self.current_speed_inches_per_sec = 0.0
        self.max_speed_pixels_per_sec = 0.0
        self.max_speed_inches_per_sec = 0.0
        
        print("Odometer reset!")


def load_config() -> dict:
    """Load configuration from config.json file."""
    default_config = {
        "mouse_dpi": 1000,
        "track_axis": "both",
        "update_interval": 0.1,
        "verbose": False,
        "mqtt": {
            "enabled": False,
            "broker": "localhost",
            "port": 1883,
            "username": "",
            "password": "",
            "topic": "mouseodometer/distance",
            "qos": 0,
            "retain": False,
            "report_interval": 5.0
        }
    }
    
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
        # Merge with defaults for missing keys
        for key, value in default_config.items():
            if key not in config:
                config[key] = value
        return config
    except (FileNotFoundError, json.JSONDecodeError):
        print("Using default configuration (config.json not found or invalid)")
        return default_config




def main():
    """Main application entry point."""
    print("Mouse Odometer - USB HID Mouse Movement Tracker")
    print("=" * 50)

    # Load configuration
    config = load_config()
    print(f"Configuration: DPI={config['mouse_dpi']}, Axis={config['track_axis']}")
    
    # Create and start odometer
    odometer = MouseOdometer(
        dpi=config['mouse_dpi'], 
        track_axis=config['track_axis'],
        mqtt_config=config.get('mqtt', {})
    )
    
    odometer.start()
    try:
        odometer.run_evdev_loop()
    finally:
        odometer.stop()


if __name__ == "__main__":
    main()