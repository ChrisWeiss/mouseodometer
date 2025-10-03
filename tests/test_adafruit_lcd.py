#!/usr/bin/env python3
"""
Test using the correct Adafruit CharLCD library
"""

import time

def test_adafruit_lcd():
    """Test using the proper Adafruit library"""
    try:
        # Try to import the correct Adafruit library
        import Adafruit_CharLCD as LCD
        
        print("✅ Adafruit CharLCD library found")
        
        # Initialize the LCD
        lcd = LCD.Adafruit_CharLCDPlate()
        
        print("✅ LCD initialized with Adafruit library")
        
        # Test basic display
        lcd.clear()
        lcd.message("Mouse Odometer\nTest OK!")
        time.sleep(2)
        
        # Test button detection
        print("Testing buttons with Adafruit library...")
        print("Press buttons to test (Ctrl+C to exit)")
        
        try:
            while True:
                if lcd.is_pressed(LCD.SELECT):
                    print("🔥 SELECT button pressed!")
                    lcd.message("SELECT\nPressed!")
                    time.sleep(0.5)
                elif lcd.is_pressed(LCD.LEFT):
                    print("🔥 LEFT button pressed!")
                    lcd.message("LEFT\nPressed!")
                    time.sleep(0.5)
                elif lcd.is_pressed(LCD.UP):
                    print("🔥 UP button pressed!")
                    lcd.message("UP\nPressed!")
                    time.sleep(0.5)
                elif lcd.is_pressed(LCD.DOWN):
                    print("🔥 DOWN button pressed!")
                    lcd.message("DOWN\nPressed!")
                    time.sleep(0.5)
                elif lcd.is_pressed(LCD.RIGHT):
                    print("🔥 RIGHT button pressed!")
                    lcd.message("RIGHT\nPressed!")
                    time.sleep(0.5)
                
                time.sleep(0.01)
                
        except KeyboardInterrupt:
            print("\nStopping test...")
        
        # Test fast scrolling
        print("Testing fast scrolling...")
        lcd.clear()
        lcd.message("Fast Scroll\nTest")
        time.sleep(1)
        
        message = "This is a very long message that should scroll quickly across the display to test the scrolling functionality"
        lcd.clear()
        lcd.message(message)
        
        for i in range(len(message)):
            time.sleep(0.01)  # Very fast scrolling
            lcd.move_left()
        
        lcd.clear()
        lcd.message("Scroll Test\nComplete!")
        time.sleep(2)
        
        print("✅ Adafruit LCD test completed")
        return True
        
    except ImportError:
        print("❌ Adafruit CharLCD library not found")
        print("Installing Adafruit CharLCD library...")
        return False
    except Exception as e:
        print(f"❌ Error with Adafruit library: {e}")
        return False

if __name__ == "__main__":
    test_adafruit_lcd()
