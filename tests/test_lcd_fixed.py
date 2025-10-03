#!/usr/bin/env python3
"""
Fixed test script for Adafruit 16x2 Character LCD + Keypad
Tests LCD functionality with proper backlight and button detection
"""

import time
from lcd_display import LCDDisplay

def test_lcd_comprehensive():
    """Comprehensive LCD test with all fixes"""
    print("Comprehensive LCD Test")
    print("=" * 40)
    
    lcd = LCDDisplay()
    
    if not lcd.is_enabled():
        print("❌ LCD display not available")
        return False
    
    print("✅ LCD Display initialized successfully!")
    
    # Test 1: Basic display with backlight
    print("\nTest 1: Basic display with backlight")
    lcd.display_message("Mouse Odometer", "LCD Test OK!")
    time.sleep(2)
    
    # Test 2: Backlight control
    print("\nTest 2: Backlight control")
    lcd.display_message("Backlight ON", "Test")
    time.sleep(1)
    lcd.set_backlight(False)
    lcd.display_message("Backlight OFF", "Test")
    time.sleep(1)
    lcd.set_backlight(True)
    lcd.display_message("Backlight ON", "Test")
    time.sleep(1)
    
    # Test 3: Fast scrolling text
    print("\nTest 3: Fast scrolling text")
    long_text = "This is a long message that should scroll quickly across the display to test the functionality"
    
    for i in range(len(long_text) - 15):
        display_text = long_text[i:i+16]
        lcd.display_message(display_text, "Scrolling...")
        time.sleep(0.03)  # Very fast scrolling
    
    # Test 4: Display modes
    print("\nTest 4: Display modes")
    modes = ["total_distance", "session_distance", "current_speed"]
    for mode in modes:
        print(f"Testing mode: {mode}")
        lcd.set_display_mode(mode)
        lcd.display_mouse_data(123.45, 67.89, 5.2, 800)
        time.sleep(1)
    
    # Test 5: Button detection
    print("\nTest 5: Button detection")
    print("Press SELECT button to cycle modes (Ctrl+C to exit)")
    
    # Set up callback for SELECT button
    def on_mode_change(new_mode):
        print(f"Mode changed to: {new_mode}")
        lcd.display_mouse_data(123.45, 67.89, 5.2, 800)
    
    lcd.set_button_callback("SELECT", on_mode_change)
    
    # Start button monitoring
    lcd.start_button_monitoring()
    
    # Display initial message
    lcd.display_message("Press SELECT", "to cycle modes")
    
    # Wait for user interaction
    try:
        print("Waiting for button presses...")
        for i in range(50):  # Wait for up to 5 seconds
            time.sleep(0.1)
            if lcd.get_current_mode() != "total_distance":  # Check if mode changed
                break
    except KeyboardInterrupt:
        print("\nStopping test...")
    
    # Test 6: Final status
    print("\nTest 6: Final status")
    lcd.display_status("All Tests", "Completed!")
    time.sleep(2)
    
    # Clean up
    lcd.cleanup()
    print("✅ LCD test completed successfully!")
    return True

def test_buttons_only():
    """Test only button detection"""
    print("\nButton Detection Test")
    print("=" * 30)
    
    lcd = LCDDisplay()
    
    if not lcd.is_enabled():
        print("❌ LCD display not available")
        return False
    
    print("Testing individual button detection...")
    
    # Test each button individually
    button_names = ["SELECT", "LEFT", "UP", "DOWN", "RIGHT"]
    
    for button_name in button_names:
        print(f"Testing {button_name} button...")
        lcd.display_message(f"Press {button_name}", "button now")
        
        # Wait for button press
        start_time = time.time()
        while time.time() - start_time < 3:  # 3 second timeout
            if lcd.is_button_pressed(button_name):
                print(f"✅ {button_name} button detected!")
                lcd.display_message(f"{button_name} OK", "Button works!")
                time.sleep(1)
                break
            time.sleep(0.01)
        else:
            print(f"❌ {button_name} button not detected")
            lcd.display_message(f"{button_name} FAIL", "No response")
            time.sleep(1)
    
    lcd.cleanup()
    return True

if __name__ == "__main__":
    print("Adafruit 16x2 LCD + Keypad Fixed Test")
    print("=" * 50)
    
    # Run comprehensive test
    success = test_lcd_comprehensive()
    
    if success:
        print("\n" + "=" * 50)
        print("Running button-only test...")
        test_buttons_only()
    
    print("\nTest completed!")
