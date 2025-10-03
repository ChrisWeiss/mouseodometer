#!/usr/bin/env python3
"""
Simple mouse test without complex error handling
"""

import time
import sys
import evdev

def simple_mouse_test():
    """Simple mouse movement test"""
    print("Simple Mouse Movement Test")
    print("=" * 30)
    
    # Find mouse devices
    mouse_devices = []
    try:
        for item in os.listdir('/dev/input'):
            if item.startswith('event'):
                device_path = f'/dev/input/{item}'
                try:
                    device = evdev.InputDevice(device_path)
                    if evdev.ecodes.EV_REL in device.capabilities():
                        mouse_devices.append(device_path)
                        print(f"✅ Mouse device: {device_path} - {device.name}")
                except Exception:
                    pass
    except Exception as e:
        print(f"❌ Error finding devices: {e}")
        return False
    
    if not mouse_devices:
        print("❌ No mouse devices found!")
        return False
    
    # Test reading from first mouse device
    device_path = mouse_devices[0]
    print(f"\nTesting device: {device_path}")
    print("Move your mouse to test (Ctrl+C to stop)...")
    
    try:
        device = evdev.InputDevice(device_path)
        
        # Don't grab the device - just read from it
        for event in device.read_loop():
            if event.type == evdev.ecodes.EV_REL:
                if event.code == evdev.ecodes.REL_X:
                    print(f"X: {event.value}")
                elif event.code == evdev.ecodes.REL_Y:
                    print(f"Y: {event.value}")
                    
    except KeyboardInterrupt:
        print("\nTest stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    
    print("✅ Simple mouse test completed")
    return True

if __name__ == "__main__":
    import os
    simple_mouse_test()
