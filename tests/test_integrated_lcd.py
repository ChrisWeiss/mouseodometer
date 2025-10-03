#!/usr/bin/env python3
"""
Test script for integrated mouse odometer with LCD
"""

import time
import sys
from mouse_odometer_with_lcd import MouseOdometerWithLCD

def test_integrated_lcd():
    """Test the integrated mouse odometer with LCD"""
    print("Testing Integrated Mouse Odometer with LCD")
    print("=" * 50)
    
    # LCD configuration
    lcd_config = {
        'enabled': True,
        'motion_timeout': 3.0  # 3 second timeout
    }
    
    # Initialize mouse odometer with LCD
    odometer = MouseOdometerWithLCD(
        dpi=800,
        track_axis="both",
        lcd_config=lcd_config
    )
    
    print("✅ Mouse Odometer with LCD initialized")
    
    # Test 1: Initial state
    print("\n1. Testing initial state...")
    odometer.start()
    print("LCD should show 'Mouse Odometer - Ready!' with backlight on")
    time.sleep(2)
    
    # Test 2: Simulate mouse movement
    print("\n2. Simulating mouse movement...")
    print("Simulating various mouse movements...")
    
    # Simulate different types of mouse movement
    movements = [
        (10, 5),   # Small movement
        (20, -15), # Medium movement
        (5, 30),   # Vertical movement
        (-25, 10), # Large movement
        (0, 0),    # No movement
    ]
    
    for i, (dx, dy) in enumerate(movements):
        print(f"Movement {i+1}: dx={dx}, dy={dy}")
        odometer.process_movement(dx, dy)
        time.sleep(1)
    
    # Test 3: Check statistics
    print("\n3. Checking statistics...")
    stats = odometer.get_stats()
    print(f"Total distance: {stats['total_distance_inches']:.2f}\"")
    print(f"Session distance: {stats['session_distance_inches']:.2f}\"")
    print(f"Current speed: {stats['current_speed_inches_per_sec']:.2f}\"/s")
    print(f"Max speed: {stats['max_speed_inches_per_sec']:.2f}\"/s")
    
    # Test 4: Motion timeout
    print("\n4. Testing motion timeout...")
    print("Waiting for motion timeout (3 seconds)...")
    time.sleep(4)
    print("LCD backlight should be OFF now")
    
    # Test 5: Resume movement
    print("\n5. Testing resumed movement...")
    print("Simulating more mouse movement...")
    for i in range(5):
        dx = 15 + i * 2
        dy = 10 + i * 3
        odometer.process_movement(dx, dy)
        time.sleep(0.5)
    
    # Test 6: Final statistics
    print("\n6. Final statistics...")
    stats = odometer.get_stats()
    print(f"Total distance: {stats['total_distance_inches']:.2f}\"")
    print(f"Session distance: {stats['session_distance_inches']:.2f}\"")
    print(f"Current speed: {stats['current_speed_inches_per_sec']:.2f}\"/s")
    print(f"Max speed: {stats['max_speed_inches_per_sec']:.2f}\"/s")
    print(f"Elapsed time: {stats['elapsed_time']:.1f}s")
    
    # Test 7: Stop odometer
    print("\n7. Stopping odometer...")
    odometer.stop()
    print("LCD should show 'Mouse Odometer - Stopped' then turn off")
    
    print("\n✅ Integrated LCD test completed successfully")
    return True

def test_lcd_only():
    """Test LCD without mouse odometer"""
    print("\nTesting LCD only...")
    
    from motion_lcd import MotionLCD
    
    lcd = MotionLCD()
    
    if not lcd.is_enabled():
        print("❌ LCD not available")
        return False
    
    print("✅ LCD initialized")
    
    # Test basic functionality
    lcd.display_message("LCD Test", "Basic Function", force_backlight=True)
    time.sleep(2)
    
    # Test motion detection
    lcd.detect_motion(5.2)
    lcd.update_display(123.45, 67.89, 5.2, 800)
    time.sleep(2)
    
    # Test timeout
    lcd.set_motion_timeout(2.0)
    time.sleep(3)
    
    lcd.cleanup()
    print("✅ LCD only test completed")
    return True

if __name__ == "__main__":
    print("Mouse Odometer with Motion-Activated LCD Test")
    print("=" * 60)
    
    # Test LCD only first
    test_lcd_only()
    
    # Test integrated system
    test_integrated_lcd()
    
    print("\n🎉 All tests completed!")
