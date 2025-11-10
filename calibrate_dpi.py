#!/usr/bin/env python3
"""
Mouse DPI Calibration Script

This script helps you determine the correct DPI setting for your mouse
by measuring actual physical movement and comparing it to reported movement.

Copyright (c) 2025 Mouse Odometer Project
MIT License - see LICENSE file for details
"""

import time
import math
import configparser
import os
import sys
from typing import List, Tuple

# Headless Pi: use evdev/raw only
try:
    import evdev
except Exception:
    evdev = None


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


class MouseCalibrator:
    """Calibrate mouse DPI by measuring physical movement."""
    
    def __init__(self):
        self.current_dpi = 1000  # Starting DPI
        self.measurements = []
        self.total_movement = 0.0
        self.start_time = None
        self.is_measuring = False
        
    def process_movement(self, dx: int, dy: int) -> None:
        """Process mouse movement during calibration."""
        if not self.is_measuring:
            return
            
        # Calculate distance moved
        distance = math.sqrt(dx*dx + dy*dy)
        self.total_movement += distance
        
        # Show real-time progress
        elapsed = time.time() - self.start_time
        print(f"\rMovement: {self.total_movement:.1f} pixels ({elapsed:.1f}s)", end="", flush=True)
    
    def run_measurement(self, measurement_num: int, axis: str) -> float:
        """Run a single measurement for the specified axis."""
        print(f"\n=== Measurement {measurement_num}/5 ===")
        print(f"Move your mouse exactly 12 inches along the {axis.upper()}-axis")
        print("Press ENTER when ready to start measuring...")
        input()
        
        print("Starting measurement in 3...")
        time.sleep(1)
        print("2...")
        time.sleep(1)
        print("1...")
        time.sleep(1)
        print("GO! Move your mouse 12 inches now!")
        
        # Reset counters
        self.total_movement = 0.0
        self.start_time = time.time()
        self.is_measuring = True
        
        # Measure for 10 seconds or until user stops
        try:
            self._measure_loop(axis)
        except KeyboardInterrupt:
            print("\nMeasurement stopped by user")
        
        self.is_measuring = False
        elapsed = time.time() - self.start_time
        
        print(f"\nMeasured: {self.total_movement:.1f} pixels in {elapsed:.1f} seconds")
        
        # Calculate DPI for this measurement
        if self.total_movement > 0:
            measured_dpi = self.total_movement / 12.0  # 12 inches
            print(f"Calculated DPI: {measured_dpi:.0f}")
            return measured_dpi
        else:
            print("No movement detected!")
            return None
    
    def _measure_loop(self, axis: str) -> None:
        """Run the measurement loop."""
        if not evdev:
            print("evdev not available; install 'evdev' to use calibration")
            return

        # Find mouse devices
        devices = find_mouse_devices()
        if not devices:
            print("No mouse devices found.")
            return

        if not check_permissions(devices):
            print("Permission denied accessing mouse devices.")
            print("Run: sudo usermod -a -G input $USER")
            return

        # Setup devices
        event_devices = []
        raw_devices = []
        
        for path in devices:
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
            return

        # Measure for up to 10 seconds
        start_time = time.time()
        while time.time() - start_time < 10.0 and self.is_measuring:
            # Process evdev events
            for path, dev in event_devices:
                try:
                    for event in dev.read():
                        if event.type == evdev.ecodes.EV_REL:
                            if event.code == evdev.ecodes.REL_X and axis.lower() == 'x':
                                self.process_movement(event.value, 0)
                            elif event.code == evdev.ecodes.REL_Y and axis.lower() == 'y':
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
                        
                        # Filter by axis
                        if axis.lower() == 'x':
                            dy = 0
                        elif axis.lower() == 'y':
                            dx = 0
                            
                        if dx != 0 or dy != 0:
                            self.process_movement(dx, dy)
                except Exception:
                    pass
            
            time.sleep(0.01)
        
        # Cleanup
        for _, fd in raw_devices:
            try:
                os.close(fd)
            except Exception:
                pass
    
    def run_calibration(self) -> None:
        """Run the complete calibration process."""
        print("Mouse DPI Calibration")
        print("=" * 50)
        print("This script will help you determine the correct DPI setting")
        print("for your mouse by measuring physical movement.")
        print()
        print("You will be asked to move your mouse exactly 12 inches")
        print("along each axis 5 times. Use a ruler to measure accurately.")
        print()
        
        # Choose axis to calibrate
        print("Which axis would you like to calibrate?")
        print("1. X-axis (horizontal)")
        print("2. Y-axis (vertical)")
        print("3. Both axes (recommended)")
        
        while True:
            choice = input("Enter choice (1-3): ").strip()
            if choice in ['1', '2', '3']:
                break
            print("Please enter 1, 2, or 3")
        
        axes = []
        if choice == '1':
            axes = ['x']
        elif choice == '2':
            axes = ['y']
        else:
            axes = ['x', 'y']
        
        all_measurements = {}
        
        for axis in axes:
            print(f"\n{'='*60}")
            print(f"CALIBRATING {axis.upper()}-AXIS")
            print(f"{'='*60}")
            
            measurements = []
            
            for i in range(1, 6):
                measurement = self.run_measurement(i, axis)
                if measurement is not None:
                    measurements.append(measurement)
                    print(f"Measurement {i}: {measurement:.0f} DPI")
                else:
                    print(f"Measurement {i}: Failed")
            
            if measurements:
                # Calculate average DPI
                avg_dpi = sum(measurements) / len(measurements)
                all_measurements[axis] = {
                    'measurements': measurements,
                    'average': avg_dpi,
                    'min': min(measurements),
                    'max': max(measurements)
                }
                
                print(f"\n{axis.upper()}-axis Results:")
                print(f"  Measurements: {measurements}")
                print(f"  Average DPI: {avg_dpi:.0f}")
                print(f"  Range: {min(measurements):.0f} - {max(measurements):.0f}")
            else:
                print(f"\n{axis.upper()}-axis calibration failed!")
        
        # Update configuration
        if all_measurements:
            self._update_config(all_measurements)
        else:
            print("\nCalibration failed! No valid measurements.")
    
    def _update_config(self, measurements: dict) -> None:
        """Update the configuration file with calibrated DPI."""
        print(f"\n{'='*60}")
        print("CALIBRATION COMPLETE")
        print(f"{'='*60}")
        
        # Calculate recommended DPI
        if 'x' in measurements and 'y' in measurements:
            # Use average of both axes
            recommended_dpi = int((measurements['x']['average'] + measurements['y']['average']) / 2)
            print(f"Recommended DPI: {recommended_dpi}")
        elif 'x' in measurements:
            recommended_dpi = int(measurements['x']['average'])
            print(f"Recommended DPI (X-axis): {recommended_dpi}")
        elif 'y' in measurements:
            recommended_dpi = int(measurements['y']['average'])
            print(f"Recommended DPI (Y-axis): {recommended_dpi}")
        else:
            print("No valid measurements to calculate DPI")
            return
        
        # Load current config
        config_file = 'config.ini'
        old_dpi = 1000
        
        try:
            config = configparser.ConfigParser()
            config.read(config_file)
            
            if config.has_section('mouse'):
                old_dpi = config.getint('mouse', 'dpi', fallback=1000)
            else:
                config.add_section('mouse')
            
            # Update DPI
            config.set('mouse', 'dpi', str(recommended_dpi))
            
            # Ensure other required options exist with defaults
            if not config.has_option('mouse', 'track_axis'):
                config.set('mouse', 'track_axis', 'both')
            if not config.has_option('mouse', 'device'):
                config.set('mouse', 'device', 'null')
            
            # Save config
            with open(config_file, 'w') as f:
                config.write(f)
            
            print(f"\n✓ Configuration updated!")
            print(f"  Old DPI: {old_dpi}")
            print(f"  New DPI: {recommended_dpi}")
            print(f"  Config saved to: {config_file}")
        except Exception as e:
            print(f"\n✗ Failed to save configuration: {e}")
            print(f"Manually update {config_file} with dpi = {recommended_dpi} in the [mouse] section")
        
        print(f"\nYou can now run the mouse odometer with:")
        print(f"  ./run_pi.sh")


def main():
    """Main calibration entry point."""
    if not evdev:
        print("Error: evdev not available")
        print("Install with: sudo apt install python3-evdev")
        sys.exit(1)
    
    calibrator = MouseCalibrator()
    
    try:
        calibrator.run_calibration()
    except KeyboardInterrupt:
        print("\n\nCalibration cancelled by user")
    except Exception as e:
        print(f"\nError during calibration: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
