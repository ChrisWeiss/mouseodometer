#!/usr/bin/env python3
"""
Check physical connections for Adafruit 16x2 LCD + Keypad
"""

import time
import board
import digitalio

def check_connections():
    """Check if the keypad is physically connected"""
    print("Checking Adafruit 16x2 LCD + Keypad Connections")
    print("=" * 50)
    
    print("\n1. Checking if keypad is connected to GPIO pins...")
    
    # Test all possible GPIO pins that might be used
    test_pins = [
        (board.D4, "GPIO 4"),
        (board.D5, "GPIO 5"), 
        (board.D6, "GPIO 6"),
        (board.D16, "GPIO 16"),
        (board.D17, "GPIO 17"),
        (board.D18, "GPIO 18"),
        (board.D19, "GPIO 19"),
        (board.D20, "GPIO 20"),
        (board.D21, "GPIO 21"),
        (board.D22, "GPIO 22"),
        (board.D23, "GPIO 23"),
        (board.D24, "GPIO 24"),
        (board.D25, "GPIO 25"),
        (board.D26, "GPIO 26"),
        (board.D27, "GPIO 27"),
    ]
    
    connected_pins = []
    
    for pin, name in test_pins:
        try:
            gpio_pin = digitalio.DigitalInOut(pin)
            gpio_pin.direction = digitalio.Direction.INPUT
            gpio_pin.pull = digitalio.Pull.UP
            connected_pins.append((pin, name, gpio_pin))
            print(f"✅ {name} accessible")
        except Exception as e:
            print(f"❌ {name} not accessible: {e}")
    
    print(f"\nFound {len(connected_pins)} accessible GPIO pins")
    
    if len(connected_pins) == 0:
        print("❌ No GPIO pins accessible - check permissions or hardware")
        return False
    
    print("\n2. Testing for button presses on all accessible pins...")
    print("Press buttons on the keypad now (Ctrl+C to exit)")
    
    try:
        while True:
            for pin, name, gpio_pin in connected_pins:
                if not gpio_pin.value:  # Button pressed
                    print(f"🔥 BUTTON PRESSED on {name}!")
                    # Wait for release
                    while not gpio_pin.value:
                        time.sleep(0.01)
                    print(f"🔥 Button released on {name}")
            
            time.sleep(0.01)
            
    except KeyboardInterrupt:
        print("\n✅ Connection test completed")
    
    return True

if __name__ == "__main__":
    check_connections()
