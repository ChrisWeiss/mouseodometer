#!/usr/bin/env python3
"""
Fast scrolling test for LCD display
"""

import time
from lcd_simple import SimpleLCDDisplay

def test_fast_scrolling():
    """Test very fast scrolling"""
    print("Testing fast scrolling...")
    
    lcd = SimpleLCDDisplay()
    
    if not lcd.is_enabled():
        print("❌ LCD display not available")
        return False
    
    print("✅ LCD Display initialized")
    
    # Test very fast scrolling
    long_text = "This is a very long message that should scroll very quickly across the display to test the scrolling functionality of the LCD screen"
    
    print("Starting fast scroll test...")
    lcd.display_message("Fast Scroll", "Test Starting")
    time.sleep(1)
    
    # Very fast scrolling - 0.01 second delay
    for i in range(len(long_text) - 15):
        display_text = long_text[i:i+16]
        lcd.display_message(display_text, "Scrolling...")
        time.sleep(0.01)  # Very fast - 10ms delay
    
    lcd.display_message("Scroll Test", "Complete!")
    time.sleep(1)
    
    lcd.cleanup()
    print("✅ Fast scroll test completed")
    return True

if __name__ == "__main__":
    test_fast_scrolling()
