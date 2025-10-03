#!/usr/bin/env python3
"""
Test script for Adafruit 16x2 Character LCD + Keypad
Tests basic LCD functionality and keypad functionality
"""

import time
from lcd_display import LCDDisplay

def test_lcd():
    """Test basic LCD functionality"""
    print("Initializing LCD display...")
    
    try:
        lcd = LCDDisplay()
        
        if not lcd.is_enabled():
            print("LCD display not available")
            return False
        
        print("LCD initialized successfully!")
        
        # Test 1: Basic display
        print("Test 1: Basic display test")
        lcd.display_message("Mouse Odometer", "LCD Test OK!")
        time.sleep(3)
        
        # Test 2: Backlight control
        print("Test 2: Backlight control")
        lcd.display_message("Backlight ON", "Test")
        time.sleep(2)
        lcd.set_backlight(False)
        lcd.display_message("Backlight OFF", "Test")
        time.sleep(2)
        lcd.set_backlight(True)
        
        # Test 3: Scrolling text
        print("Test 3: Scrolling text")
        long_text = "This is a long message that should scroll across the display to test the functionality of the LCD screen"
        
        for i in range(len(long_text) - 15):
            display_text = long_text[i:i+16]
            lcd.display_message(display_text, "Scrolling...")
            time.sleep(0.05)  # Much faster scrolling
        
        # Test 4: Display modes
        print("Test 4: Display modes")
        modes = ["total_distance", "session_distance", "current_speed"]
        for mode in modes:
            lcd.set_display_mode(mode)
            lcd.display_mouse_data(123.45, 67.89, 5.2, 800)
            time.sleep(2)
        
        # Test 5: Clear and final message
        print("Test 5: Final test")
        lcd.clear()
        lcd.display_message("LCD Test", "Complete!")
        time.sleep(2)
        
        # Clear display
        lcd.clear()
        lcd.turn_off()
        
        print("LCD test completed successfully!")
        return True
        
    except Exception as e:
        print(f"LCD test failed: {e}")
        print("\nTroubleshooting tips:")
        print("1. Check I2C is enabled: sudo raspi-config")
        print("2. Check connections: SDA to GPIO 2, SCL to GPIO 3, VCC to 5V, GND to GND")
        print("3. Check I2C devices: sudo i2cdetect -y 1")
        print("4. Adjust contrast potentiometer on the LCD")
        return False

def test_keypad():
    """Test keypad functionality"""
    print("\nTesting keypad...")
    
    try:
        lcd = LCDDisplay()
        
        if not lcd.is_enabled():
            print("LCD display not available")
            return False
        
        print("Keypad test - Press SELECT to cycle modes (Ctrl+C to exit)")
        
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
            while True:
                time.sleep(0.1)
        except KeyboardInterrupt:
            print("\nStopping keypad test...")
        
        lcd.cleanup()
        return True
        
    except Exception as e:
        print(f"Keypad test failed: {e}")
        return False

if __name__ == "__main__":
    print("Adafruit 16x2 LCD + Keypad Test")
    print("=" * 40)
    
    # Test LCD
    lcd_success = test_lcd()
    
    if lcd_success:
        print("\n✅ LCD test passed!")
        
        # Test keypad
        test_keypad()
    else:
        print("\n❌ LCD test failed!")
        print("Please check connections and I2C setup")

