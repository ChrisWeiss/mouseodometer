#!/usr/bin/env python3
"""
Simple button test script for Adafruit 16x2 Character LCD + Keypad
Tests individual button detection without LCD display
"""

import time
import board
import digitalio

def test_buttons():
    """Test button detection without LCD"""
    print("Testing button detection...")
    
    # Button pin configuration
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
            print(f"Button {name} initialized on pin {pin}")
        except Exception as e:
            print(f"Failed to initialize button {name}: {e}")
    
    print("\nButton test - Press buttons to test (Ctrl+C to exit)")
    print("Buttons should read 'Pressed' when pressed")
    
    try:
        while True:
            for name, button in buttons.items():
                if not button.value:  # Button pressed (pulled low)
                    print(f"{name} button PRESSED")
                    # Wait for release
                    while not button.value:
                        time.sleep(0.01)
                    print(f"{name} button RELEASED")
            
            time.sleep(0.01)  # Small delay
            
    except KeyboardInterrupt:
        print("\nButton test completed")

if __name__ == "__main__":
    test_buttons()
