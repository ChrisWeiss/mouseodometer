#!/usr/bin/env python3
"""
Fast Mouse Odometer with Motion-Activated LCD Display
Maximum refresh rate optimized version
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

# Import our motion LCD
try:
    from motion_lcd import MotionLCD
    LCD_AVAILABLE = True
except Exception:
    LCD_AVAILABLE = False
    print("⚠️ Motion LCD not available - running without display")


def find_mouse_devices() -> List[str]:
    """Find available mouse input devices."""
    devices = []
    try:
        for item in os.listdir('/dev/input'):
            if item.startswith('event') or item == 'mice':
                devices.append(f'/dev/input/{item}')
    except Exception:
        pass
    return devices


def check_permissions(devices: List[str]) -> bool:
    """Check if we can access mouse devices."""
    for device in devices:
        try:
            if device.endswith('mice'):
                fd = os.open(device, os.O_RDONLY | os.O_NONBLOCK)
                os.close(fd)
            else:
                dev = evdev.InputDevice(device)
                # Just test if we can create the device object
        except Exception as e:
            print(f"Permission check failed for {device}: {e}")
            return False
    return True


class MQTTReporter:
    """MQTT reporting for mouse odometer data."""
    
    def __init__(self, config: dict):
        self.config = config
        self.client = None
        self.connected = False
        
    def connect(self):
        """Connect to MQTT broker."""
        if not mqtt or not self.config.get('enabled', False):
            return
            
        try:
            self.client = mqtt.Client()
            self.client.connect(
                self.config.get('host', 'localhost'),
                self.config.get('port', 1883),
                self.config.get('keepalive', 60)
            )
            self.connected = True
        except Exception as e:
            print(f"MQTT connection failed: {e}")
    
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
            
            topic = self.config.get('topic', 'mouse_odometer/distance')
            self.client.publish(topic, json.dumps(data))
        except Exception as e:
            print(f"MQTT report failed: {e}")


class FastMouseOdometerWithLCD:
    """Fast mouse odometer with motion-activated LCD display - maximum refresh rate."""
    
    def __init__(self, dpi: int = 1000, track_axis: str = "both", mqtt_config: dict = None, lcd_config: dict = None):
        """
        Initialize the fast mouse odometer with LCD.
        
        Args:
            dpi: Mouse DPI (dots per inch) - default 1000 DPI
            track_axis: Which axis to track - "x", "y", or "both"
            mqtt_config: MQTT configuration dictionary
            lcd_config: LCD configuration dictionary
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
        
        # Session tracking
        self.session_start_time = time.time()
        self.session_distance_inches = 0.0
        
        # Conversion factors - direct mouse DPI to inches
        self.inches_per_pixel = 1.0 / self.dpi
        
        # Fast refresh settings
        self.last_display_update = 0
        self.display_update_interval = 0.001  # 1ms = 1000 FPS maximum
        self.last_mqtt_update = 0
        self.mqtt_update_interval = 0.1  # MQTT every 100ms
        
        # MQTT reporting
        self.mqtt_reporter = MQTTReporter(mqtt_config or {})
        if mqtt_config and mqtt_config.get('enabled', False):
            self.mqtt_reporter.connect()
        
        # LCD display
        self.lcd = None
        if LCD_AVAILABLE and lcd_config and lcd_config.get('enabled', False):
            try:
                self.lcd = MotionLCD()
                if self.lcd.is_enabled():
                    # Set motion timeout from config
                    motion_timeout = lcd_config.get('motion_timeout', 5.0)
                    self.lcd.set_motion_timeout(motion_timeout)
                    
                    # Start auto-update with maximum refresh rate
                    self.lcd.start_auto_update(self._get_lcd_data, 0.01)  # 100 FPS for LCD
                    print("✅ Fast Motion LCD display enabled (100 FPS)")
                else:
                    print("⚠️ LCD display not available")
            except Exception as e:
                print(f"⚠️ Failed to initialize LCD: {e}")
                self.lcd = None
    
    def _get_lcd_data(self):
        """Get data for LCD display."""
        return (
            self.total_distance_inches,
            self.session_distance_inches,
            self.current_speed_inches_per_sec,
            self.dpi
        )
    
    def process_movement(self, dx: int, dy: int) -> None:
        """Handle mouse movement deltas with maximum speed."""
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
        self.session_distance_inches += distance * self.inches_per_pixel
        
        if dt > 0:
            self.current_speed_pixels_per_sec = distance / dt
            self.current_speed_inches_per_sec = self.current_speed_pixels_per_sec * self.inches_per_pixel
            
            if self.current_speed_pixels_per_sec > self.max_speed_pixels_per_sec:
                self.max_speed_pixels_per_sec = self.current_speed_pixels_per_sec
                self.max_speed_inches_per_sec = self.current_speed_inches_per_sec
        
        # Fast display update - only update if enough time has passed
        if current_time - self.last_display_update >= self.display_update_interval:
            self.print_status()
            self.last_display_update = current_time
        
        # MQTT update - less frequent
        if (self.mqtt_reporter and self.mqtt_reporter.connected and 
            current_time - self.last_mqtt_update >= self.mqtt_update_interval):
            elapsed_time = time.time() - self.start_time
            self.mqtt_reporter.report_distance(
                self.total_distance_pixels,
                self.total_distance_inches,
                self.total_x_movement,
                self.total_y_movement,
                elapsed_time
            )
            self.last_mqtt_update = current_time
    
    def print_status(self) -> None:
        """Print current odometer status with maximum speed."""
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
        self.is_running = True
        self.start_time = time.time()
        self.session_start_time = time.time()
        self.session_distance_inches = 0.0
        
        if self.lcd:
            self.lcd.display_message("Fast Mouse Odometer", "Starting...", force_backlight=True)
            time.sleep(0.1)  # Reduced delay
            self.lcd.display_message("Fast Mouse Odometer", "Ready!")
            time.sleep(0.1)  # Reduced delay
        
        print("Fast Mouse Odometer started. Press Ctrl+C to stop.")
    
    def stop(self) -> None:
        """Stop tracking mouse movement."""
        self.is_running = False
        
        if self.lcd:
            self.lcd.display_message("Fast Mouse Odometer", "Stopped", force_backlight=True)
            time.sleep(0.5)  # Reduced delay
            self.lcd.cleanup()
        
        print("\nFast Mouse Odometer stopped.")
    
    def run_evdev_loop(self, device_path: Optional[str] = None) -> None:
        """Run the evdev event loop with maximum refresh rate."""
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

        # Setup devices - OPTIMIZED FOR SPEED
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

        print("Using fast evdev mode. Move the mouse.")
        
        try:
            while self.is_running:
                # Process evdev events - MAXIMUM SPEED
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
                
                # MINIMAL DELAY - Maximum refresh rate
                time.sleep(0.0001)  # 0.1ms = 10,000 FPS theoretical maximum
        except KeyboardInterrupt:
            self.stop()
        finally:
            # Cleanup
            for _, fd in raw_devices:
                try:
                    os.close(fd)
                except Exception:
                    pass

    def get_stats(self) -> dict:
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
            'dpi': self.dpi
        }


def main():
    """Main function for fast mouse odometer with LCD."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Fast Mouse Odometer with Motion-Activated LCD')
    parser.add_argument('--dpi', type=int, default=1000, help='Mouse DPI (default: 1000)')
    parser.add_argument('--axis', choices=['x', 'y', 'both'], default='both', help='Track axis (default: both)')
    parser.add_argument('--device', help='Specific input device path')
    parser.add_argument('--lcd-timeout', type=float, default=5.0, help='LCD motion timeout in seconds (default: 5.0)')
    parser.add_argument('--no-lcd', action='store_true', help='Disable LCD display')
    parser.add_argument('--display-fps', type=int, default=1000, help='Display refresh rate in FPS (default: 1000)')
    
    args = parser.parse_args()
    
    # LCD configuration
    lcd_config = {
        'enabled': not args.no_lcd,
        'motion_timeout': args.lcd_timeout
    }
    
    # Initialize fast mouse odometer with LCD
    odometer = FastMouseOdometerWithLCD(
        dpi=args.dpi,
        track_axis=args.axis,
        lcd_config=lcd_config
    )
    
    # Set display refresh rate
    if args.display_fps > 0:
        odometer.display_update_interval = 1.0 / args.display_fps
        print(f"✅ Display refresh rate set to {args.display_fps} FPS")
    
    try:
        odometer.start()
        odometer.run_evdev_loop(args.device)
    finally:
        odometer.stop()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
