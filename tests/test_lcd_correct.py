#!/usr/bin/env python3
"""
Correct test for Adafruit 16x2 Character LCD + Keypad
Using the right approach for this specific hardware
"""

import time
import board
import busio
import digitalio
import adafruit_character_lcd.character_lcd_rgb_i2c as character_lcd

def test_lcd_correct():
    """Test LCD with correct approach for this hardware"""
    print("Testing Adafruit 16x2 LCD + Keypad")
    print("=" * 40)
    
    try:
        # Initialize I2C bus
        i2c = busio.I2C(board.SCL, board.SDA)
        print("✅ I2C bus initialized")
        
        # Initialize LCD
        lcd = character_lcd.Character_LCD_RGB_I2C(i2c, 16, 2)
        print("✅ LCD initialized")
        
        # Test basic display
        lcd.clear()
        lcd.color = [100, 100, 100]  # White backlight
        lcd.message = "Mouse Odometer\nLCD Test OK!"
        print("✅ Basic display test")
        time.sleep(2)
        
        # Test backlight control
        print("Testing backlight control...")
        lcd.color = [0, 0, 0]  # Off
        lcd.message = "Backlight OFF\nTest"
        time.sleep(1)
        lcd.color = [100, 100, 100]  # On
        lcd.message = "Backlight ON\nTest"
        time.sleep(1)
        
        # Test fast scrolling
        print("Testing fast scrolling...")
        long_text = "This is a very long message that should scroll quickly across the display to test the scrolling functionality"
        
        for i in range(len(long_text) - 15):
            display_text = long_text[i:i+16]
            lcd.message = f"{display_text}\nScrolling..."
            time.sleep(0.01)  # Very fast scrolling
        
        # Test button detection with correct GPIO pins
        print("Testing button detection...")
        print("Press buttons to test (Ctrl+C to exit)")
        
        # Button pin configuration for Adafruit 16x2 LCD + Keypad
        button_pins = {
            "SELECT": board.D5,   # GPIO 5
            "LEFT": board.D6,     # GPIO 6  
            "UP": board.D16,      # GPIO 16
            "DOWN": board.D20,    # GPIO 20
            "RIGHT": board.D21,   # GPIO 21
        }
        
        buttons = {}
        
        # Initialize buttons
        for name, pin in button_pins.items():
            try:
                button = digitalio.DigitalInOut(pin)
                button.direction = digitalio.Direction.INPUT
                button.pull = digitalio.Pull.UP
                buttons[name] = button
                print(f"✅ Button {name} initialized on pin {pin}")
            except Exception as e:
                print(f"❌ Failed to initialize button {name}: {e}")
        
        # Test button detection
        lcd.message = "Press buttons\nto test"
        
        try:
            while True:
                for name, button in buttons.items():
                    if not button.value:  # Button pressed (pulled low)
                        print(f"🔥 {name} button PRESSED!")
                        lcd.message = f"{name}\nPressed!"
                        time.sleep(0.5)
                        # Wait for release
                        while not button.value:
                            time.sleep(0.01)
                        print(f"🔥 {name} button RELEASED")
                
                time.sleep(0.01)
                
        except KeyboardInterrupt:
            print("\nStopping test...")
        
        # Final test
        lcd.clear()
        lcd.message = "Test Complete\nAll OK!"
        time.sleep(2)
        
        lcd.clear()
        lcd.color = [0, 0, 0]  # Turn off backlight
        
        print("✅ LCD test completed successfully")
        return True
        
    except Exception as e:
        print(f"❌ LCD test failed: {e}")
        print("\nTroubleshooting tips:")
        print("1. Check I2C is enabled: sudo raspi-config")
        print("2. Check connections: SDA to GPIO 2, SCL to GPIO 3, VCC to 5V, GND to GND")
        print("3. Check I2C devices: sudo i2cdetect -y 1")
        print("4. Adjust contrast potentiometer on the LCD")
        return False

if __name__ == "__main__":
    test_lcd_correct()
