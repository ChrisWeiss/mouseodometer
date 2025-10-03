#!/usr/bin/env python3
"""
Test specific mouse device
"""

import time
import evdev

def test_specific_device():
    """Test the specific mouse device that should work"""
    print("Testing Specific Mouse Device")
    print("=" * 30)
    
    # Test the PixArt mouse device specifically
    device_path = '/dev/input/event0'  # Your PixArt mouse
    
    try:
        device = evdev.InputDevice(device_path)
        print(f"✅ Device opened: {device.name}")
        print(f"Device info: {device.info}")
        print(f"Capabilities: {device.capabilities()}")
        
        # Check relative movement capabilities
        if evdev.ecodes.EV_REL in device.capabilities():
            rel_caps = device.capabilities()[evdev.ecodes.EV_REL]
            print(f"Relative movement: {rel_caps}")
            
            if evdev.ecodes.REL_X in rel_caps and evdev.ecodes.REL_Y in rel_caps:
                print("✅ X and Y movement supported")
            else:
                print("❌ X and Y movement NOT supported")
                return False
        
        print(f"\n🖱️ Move your mouse to test (Ctrl+C to stop)...")
        
        # Track movement
        x_total = 0
        y_total = 0
        event_count = 0
        
        for event in device.read_loop():
            if event.type == evdev.ecodes.EV_REL:
                if event.code == evdev.ecodes.REL_X:
                    x_total += event.value
                    print(f"X: {event.value} (total: {x_total})")
                elif event.code == evdev.ecodes.REL_Y:
                    y_total += event.value
                    print(f"Y: {event.value} (total: {y_total})")
                
                event_count += 1
                if event_count % 10 == 0:
                    print(f"📊 Total events: {event_count}, X: {x_total}, Y: {y_total}")
                    
    except KeyboardInterrupt:
        print(f"\n⏹️ Test stopped")
        print(f"📊 Final totals - X: {x_total}, Y: {y_total}, Events: {event_count}")
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    test_specific_device()
