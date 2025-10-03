#!/usr/bin/env python3
"""
Test device access for mouse odometer
"""

import os
import sys
import time
import select
import evdev

def test_device_access():
    """Test accessing mouse devices"""
    print("Testing Mouse Device Access")
    print("=" * 40)
    
    # Test 1: Check available devices
    print("1. Checking available devices...")
    devices = []
    try:
        for item in os.listdir('/dev/input'):
            if item.startswith('event') or item.startswith('mouse') or item == 'mice':
                devices.append(f'/dev/input/{item}')
    except Exception as e:
        print(f"❌ Error listing devices: {e}")
        return False
    
    print(f"Found devices: {devices}")
    
    # Test 2: Check permissions
    print("\n2. Checking device permissions...")
    for device in devices:
        try:
            f = os.open(device, os.O_RDONLY | os.O_NONBLOCK)
            os.close(f)
            print(f"✅ {device} - accessible")
        except Exception as e:
            print(f"❌ {device} - {e}")
    
    # Test 3: Test evdev access
    print("\n3. Testing evdev access...")
    for device in devices:
        try:
            dev = evdev.InputDevice(device)
            print(f"✅ {device} - {dev.name}")
            print(f"  Capabilities: {list(dev.capabilities().keys())}")
            
            # Check if it's a mouse device
            if evdev.ecodes.EV_REL in dev.capabilities():
                print(f"  🖱️ Mouse device detected!")
        except Exception as e:
            print(f"❌ {device} - {e}")
    
    # Test 4: Find mouse devices specifically
    print("\n4. Finding mouse devices...")
    mouse_devices = []
    for device in devices:
        try:
            dev = evdev.InputDevice(device)
            if evdev.ecodes.EV_REL in dev.capabilities():
                mouse_devices.append(device)
                print(f"🖱️ Mouse device: {device} - {dev.name}")
        except Exception:
            pass
    
    if not mouse_devices:
        print("❌ No mouse devices found!")
        return False
    
    print(f"Found {len(mouse_devices)} mouse device(s)")
    
    # Test 5: Test reading from mouse device
    print("\n5. Testing mouse device reading...")
    print("Move your mouse to test (Ctrl+C to stop)...")
    
    try:
        for device_path in mouse_devices:
            print(f"Testing device: {device_path}")
            device = evdev.InputDevice(device_path)
            
            # Set device to non-blocking mode
            device.grab()
            
            try:
                for event in device.read_loop():
                    if event.type == evdev.ecodes.EV_REL:
                        if event.code == evdev.ecodes.REL_X:
                            print(f"Mouse X movement: {event.value}")
                        elif event.code == evdev.ecodes.REL_Y:
                            print(f"Mouse Y movement: {event.value}")
            except KeyboardInterrupt:
                print("\nStopping test...")
                break
            finally:
                device.ungrab()
                
    except Exception as e:
        print(f"❌ Error reading from mouse device: {e}")
        return False
    
    print("✅ Mouse device access test completed successfully")
    return True

if __name__ == "__main__":
    test_device_access()
