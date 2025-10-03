#!/usr/bin/env python3
"""
Basic GPIO test to verify pin access
"""

import time
import board
import digitalio

def test_gpio_basic():
    """Test basic GPIO access"""
    print("Testing basic GPIO access...")
    
    # Test pins that should be used for buttons
    test_pins = {
        "GPIO5": board.D5,
        "GPIO6": board.D6,
        "GPIO16": board.D16,
        "GPIO20": board.D20,
        "GPIO21": board.D21,
    }
    
    pins = {}
    
    # Initialize pins
    for name, pin in test_pins.items():
        try:
            gpio_pin = digitalio.DigitalInOut(pin)
            gpio_pin.direction = digitalio.Direction.INPUT
            gpio_pin.pull = digitalio.Pull.UP
            pins[name] = gpio_pin
            print(f"✅ {name} initialized successfully")
        except Exception as e:
            print(f"❌ Failed to initialize {name}: {e}")
    
    print("\nGPIO test - Press buttons to test (Ctrl+C to exit)")
    print("Buttons should read 'PRESSED' when pressed")
    
    try:
        while True:
            for name, pin in pins.items():
                if not pin.value:  # Button pressed (pulled low)
                    print(f"🔥 {name} PRESSED!")
                    # Wait for release
                    while not pin.value:
                        time.sleep(0.01)
                    print(f"🔥 {name} RELEASED")
            
            time.sleep(0.01)
            
    except KeyboardInterrupt:
        print("\n✅ GPIO test completed")

if __name__ == "__main__":
    test_gpio_basic()
