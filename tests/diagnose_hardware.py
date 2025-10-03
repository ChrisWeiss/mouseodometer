#!/usr/bin/env python3
"""
Hardware diagnostic script for Adafruit 16x2 LCD + Keypad
"""

import time
import board
import digitalio

def diagnose_hardware():
    """Comprehensive hardware diagnostic"""
    print("Adafruit 16x2 LCD + Keypad Hardware Diagnostic")
    print("=" * 50)
    
    # Test 1: Check if we can access GPIO at all
    print("\n1. Testing GPIO access...")
    try:
        # Try to access a simple GPIO pin
        test_pin = digitalio.DigitalInOut(board.D18)  # GPIO 18
        test_pin.direction = digitalio.Direction.OUTPUT
        test_pin.value = True
        time.sleep(0.1)
        test_pin.value = False
        print("✅ GPIO access working")
    except Exception as e:
        print(f"❌ GPIO access failed: {e}")
        return False
    
    # Test 2: Check button pins with different approaches
    print("\n2. Testing button pins...")
    
    # Different possible pin assignments for the keypad
    button_configs = [
        {
            "name": "Standard Adafruit",
            "pins": {
                "SELECT": board.D5,
                "LEFT": board.D6,
                "UP": board.D16,
                "DOWN": board.D20,
                "RIGHT": board.D21,
            }
        },
        {
            "name": "Alternative 1",
            "pins": {
                "SELECT": board.D4,
                "LEFT": board.D17,
                "UP": board.D22,
                "DOWN": board.D23,
                "RIGHT": board.D24,
            }
        },
        {
            "name": "Alternative 2", 
            "pins": {
                "SELECT": board.D18,
                "LEFT": board.D19,
                "UP": board.D25,
                "DOWN": board.D26,
                "RIGHT": board.D27,
            }
        }
    ]
    
    for config in button_configs:
        print(f"\nTesting {config['name']} configuration...")
        buttons = {}
        
        # Initialize buttons
        for name, pin in config['pins'].items():
            try:
                button = digitalio.DigitalInOut(pin)
                button.direction = digitalio.Direction.INPUT
                button.pull = digitalio.Pull.UP
                buttons[name] = button
                print(f"  ✅ {name} initialized on {pin}")
            except Exception as e:
                print(f"  ❌ {name} failed: {e}")
        
        # Test for button presses
        print(f"  Testing {config['name']} buttons (press any button)...")
        start_time = time.time()
        button_found = False
        
        while time.time() - start_time < 3:  # 3 second timeout
            for name, button in buttons.items():
                if not button.value:  # Button pressed
                    print(f"  🔥 {name} button PRESSED!")
                    button_found = True
                    # Wait for release
                    while not button.value:
                        time.sleep(0.01)
                    print(f"  🔥 {name} button RELEASED")
                    break
            if button_found:
                break
            time.sleep(0.01)
        
        if not button_found:
            print(f"  ❌ No buttons detected with {config['name']}")
    
    # Test 3: Check I2C communication
    print("\n3. Testing I2C communication...")
    try:
        import busio
        i2c = busio.I2C(board.SCL, board.SDA)
        print("✅ I2C bus accessible")
        
        # Try to scan for devices
        while not i2c.try_lock():
            pass
        try:
            devices = i2c.scan()
            print(f"✅ I2C devices found: {[hex(addr) for addr in devices]}")
        finally:
            i2c.unlock()
            
    except Exception as e:
        print(f"❌ I2C test failed: {e}")
    
    # Test 4: Check if LCD is working
    print("\n4. Testing LCD display...")
    try:
        import adafruit_character_lcd.character_lcd_rgb_i2c as character_lcd
        
        i2c = busio.I2C(board.SCL, board.SDA)
        lcd = character_lcd.Character_LCD_RGB_I2C(i2c, 16, 2)
        
        lcd.clear()
        lcd.color = [100, 100, 100]  # White backlight
        lcd.message = "Hardware Test\nLCD Working!"
        print("✅ LCD display working")
        time.sleep(2)
        
        lcd.clear()
        lcd.color = [0, 0, 0]  # Turn off backlight
        
    except Exception as e:
        print(f"❌ LCD test failed: {e}")
    
    print("\n" + "=" * 50)
    print("Diagnostic complete!")
    print("\nTroubleshooting tips:")
    print("1. Check physical connections:")
    print("   - VCC to 5V (Pin 2 or 4)")
    print("   - GND to Ground (Pin 6, 9, 14, 20, 25, 30, 34, or 39)")
    print("   - SDA to GPIO 2 (Pin 3)")
    print("   - SCL to GPIO 3 (Pin 5)")
    print("2. Check keypad is properly seated on GPIO pins")
    print("3. Try running with sudo if permissions are an issue")
    print("4. Check if the keypad has a different pin layout")

if __name__ == "__main__":
    diagnose_hardware()
