#!/usr/bin/env python3
"""
Debug mouse movement detection
"""

import time
import evdev
import os

def debug_mouse_movement():
    """Debug mouse movement detection"""
    print("Debug Mouse Movement Detection")
    print("=" * 40)
    
    # Find all mouse devices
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
                        print(f"  Capabilities: {list(device.capabilities().keys())}")
                except Exception as e:
                    print(f"❌ {device_path}: {e}")
    except Exception as e:
        print(f"❌ Error listing devices: {e}")
        return False
    
    if not mouse_devices:
        print("❌ No mouse devices found!")
        return False
    
    print(f"\nFound {len(mouse_devices)} mouse device(s)")
    
    # Test each device
    for device_path in mouse_devices:
        print(f"\n🔍 Testing device: {device_path}")
        try:
            device = evdev.InputDevice(device_path)
            print(f"Device name: {device.name}")
            print(f"Device info: {device.info}")
            print(f"Capabilities: {device.capabilities()}")
            
            # Check if device has relative movement capabilities
            if evdev.ecodes.EV_REL in device.capabilities():
                rel_caps = device.capabilities()[evdev.ecodes.EV_REL]
                print(f"Relative movement capabilities: {rel_caps}")
                
                # Check for X and Y movement
                if evdev.ecodes.REL_X in rel_caps:
                    print("✅ X movement supported")
                else:
                    print("❌ X movement NOT supported")
                    
                if evdev.ecodes.REL_Y in rel_caps:
                    print("✅ Y movement supported")
                else:
                    print("❌ Y movement NOT supported")
            
            print(f"\n📱 Testing {device_path} - Move your mouse now (Ctrl+C to stop)...")
            
            try:
                for event in device.read_loop():
                    if event.type == evdev.ecodes.EV_REL:
                        if event.code == evdev.ecodes.REL_X:
                            print(f"🖱️ X movement: {event.value}")
                        elif event.code == evdev.ecodes.REL_Y:
                            print(f"🖱️ Y movement: {event.value}")
                        else:
                            print(f"🖱️ Other relative movement: {event.code} = {event.value}")
                    elif event.type == evdev.ecodes.EV_KEY:
                        print(f"🔘 Button event: {event.code} = {event.value}")
                    else:
                        print(f"📊 Other event: type={event.type}, code={event.code}, value={event.value}")
                        
            except KeyboardInterrupt:
                print(f"\n⏹️ Stopped testing {device_path}")
                break
            except Exception as e:
                print(f"❌ Error reading from {device_path}: {e}")
                
        except Exception as e:
            print(f"❌ Error opening {device_path}: {e}")
    
    print("\n✅ Debug completed")
    return True

if __name__ == "__main__":
    debug_mouse_movement()
