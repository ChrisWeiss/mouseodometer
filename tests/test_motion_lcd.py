#!/usr/bin/env python3
"""
Test script for motion-activated LCD display
"""

import time
from motion_lcd import MotionLCD

def test_motion_lcd():
    """Test motion-activated LCD functionality"""
    print("Testing Motion-Activated LCD Display")
    print("=" * 40)
    
    lcd = MotionLCD()
    
    if not lcd.is_enabled():
        print("❌ Motion LCD display not available")
        return False
    
    print("✅ Motion LCD Display initialized")
    
    # Test 1: Initial state (backlight off)
    print("\n1. Testing initial state...")
    lcd.display_message("Mouse Odometer", "Waiting for motion...")
    print("LCD should be on but backlight should be off")
    time.sleep(2)
    
    # Test 2: Motion detection
    print("\n2. Testing motion detection...")
    print("Simulating mouse motion...")
    lcd.detect_motion(5.2)  # Simulate motion
    lcd.update_display(123.45, 67.89, 5.2, 800)
    print("Backlight should now be ON")
    time.sleep(3)
    
    # Test 3: Motion timeout
    print("\n3. Testing motion timeout...")
    lcd.set_motion_timeout(3.0)  # 3 second timeout
    print("Waiting for motion timeout (3 seconds)...")
    time.sleep(4)
    print("Backlight should now be OFF")
    
    # Test 4: Display modes
    print("\n4. Testing display modes...")
    modes = ["total_distance", "session_distance", "current_speed"]
    for mode in modes:
        print(f"Testing mode: {mode}")
        lcd.set_display_mode(mode)
        lcd.detect_motion(3.5)  # Simulate motion
        lcd.update_display(123.45, 67.89, 3.5, 800)
        time.sleep(2)
    
    # Test 5: Continuous motion simulation
    print("\n5. Testing continuous motion...")
    print("Simulating continuous mouse movement...")
    for i in range(10):
        speed = 2.0 + (i % 3)  # Varying speed
        distance = 100.0 + i * 5.0
        lcd.detect_motion(speed)
        lcd.update_display(distance, 50.0 + i * 2.0, speed, 800)
        time.sleep(0.5)
    
    # Test 6: Motion stops
    print("\n6. Testing motion stop...")
    print("Motion stopped - waiting for timeout...")
    lcd.set_motion_timeout(2.0)  # 2 second timeout
    time.sleep(3)
    print("Backlight should be OFF now")
    
    # Test 7: Manual message with forced backlight
    print("\n7. Testing manual message...")
    lcd.display_message("Manual Test", "Backlight ON", force_backlight=True)
    time.sleep(2)
    
    # Final test
    print("\n8. Final test...")
    lcd.display_message("Motion LCD", "Test Complete!")
    time.sleep(2)
    
    lcd.cleanup()
    print("✅ Motion LCD test completed successfully")
    return True

if __name__ == "__main__":
    test_motion_lcd()
