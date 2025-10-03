#!/usr/bin/env python3
"""
LCD Display Module for Mouse Odometer
Provides display functionality for the Adafruit 16x2 Character LCD + Keypad
"""

import time
import threading
from typing import Optional, Tuple, Callable
import board
import busio
import digitalio
import adafruit_character_lcd.character_lcd_rgb_i2c as character_lcd


class LCDDisplay:
    """LCD Display controller for Mouse Odometer"""
    
    def __init__(self, columns: int = 16, rows: int = 2, i2c_address: Optional[int] = None):
        """
        Initialize LCD display
        
        Args:
            columns: Number of LCD columns (default: 16)
            rows: Number of LCD rows (default: 2)
            i2c_address: I2C address of the LCD (auto-detect if None)
        """
        self.columns = columns
        self.rows = rows
        self.lcd = None
        self.enabled = False
        self.update_thread = None
        self.button_thread = None
        self.running = False
        self.current_data = {}
        self.lock = threading.Lock()
        
        # Display modes
        self.display_modes = [
            "total_distance",
            "session_distance", 
            "current_speed"
        ]
        self.current_mode = 0
        
        # Button configuration
        self.buttons = {}
        self.button_callbacks = {}
        
        self._initialize_display()
        self._initialize_buttons()
    
    def _initialize_display(self) -> bool:
        """Initialize the LCD display hardware"""
        try:
            # Initialize I2C bus
            i2c = busio.I2C(board.SCL, board.SDA)
            
            # Initialize the LCD
            self.lcd = character_lcd.Character_LCD_RGB_I2C(
                i2c, self.columns, self.rows
            )
            
            # Set initial state
            self.lcd.clear()
            # Turn on backlight with full brightness
            self.lcd.color = [100, 100, 100]  # White backlight at full brightness
            self.lcd.message = "Mouse Odometer\nInitializing..."
            
            self.enabled = True
            print("LCD Display initialized successfully")
            return True
            
        except Exception as e:
            print(f"Failed to initialize LCD display: {e}")
            self.enabled = False
            return False
    
    def _initialize_buttons(self) -> bool:
        """Initialize button inputs"""
        try:
            # Button pin configuration for Adafruit 16x2 LCD + Keypad
            # Using the correct GPIO pins for the keypad
            button_pins = {
                "SELECT": board.D5,   # GPIO 5
                "LEFT": board.D6,      # GPIO 6  
                "UP": board.D16,      # GPIO 16
                "DOWN": board.D20,     # GPIO 20
                "RIGHT": board.D21,   # GPIO 21
            }
            
            # Initialize buttons as digital inputs with pull-up resistors
            for name, pin in button_pins.items():
                try:
                    button = digitalio.DigitalInOut(pin)
                    button.direction = digitalio.Direction.INPUT
                    button.pull = digitalio.Pull.UP
                    self.buttons[name] = button
                    print(f"Button {name} initialized on pin {pin}")
                except Exception as e:
                    print(f"Failed to initialize button {name}: {e}")
                    continue
            
            print("Buttons initialized successfully")
            return True
            
        except Exception as e:
            print(f"Failed to initialize buttons: {e}")
            return False
    
    def is_enabled(self) -> bool:
        """Check if LCD display is enabled and working"""
        return self.enabled and self.lcd is not None
    
    def set_backlight(self, enabled: bool = True) -> bool:
        """
        Turn LCD backlight on or off
        
        Args:
            enabled: True to turn on backlight, False to turn off
        
        Returns:
            True if successful, False otherwise
        """
        if not self.is_enabled():
            return False
        
        try:
            with self.lock:
                if enabled:
                    self.lcd.color = [100, 100, 100]  # White backlight at full brightness
                else:
                    self.lcd.color = [0, 0, 0]   # Off
            return True
        except Exception as e:
            print(f"Failed to set backlight: {e}")
            return False
    
    def display_message(self, line1: str, line2: str = "") -> bool:
        """
        Display a two-line message on the LCD
        
        Args:
            line1: First line text
            line2: Second line text (optional)
        
        Returns:
            True if successful, False otherwise
        """
        if not self.is_enabled():
            return False
        
        try:
            with self.lock:
                # Truncate lines to fit display
                line1 = line1[:self.columns]
                line2 = line2[:self.columns]
                
                # Combine lines
                message = line1
                if line2:
                    message += f"\n{line2}"
                
                # Display message
                self.lcd.message = message
                
            return True
            
        except Exception as e:
            print(f"Failed to display message: {e}")
            return False
    
    def display_mouse_data(self, total_distance: float, session_distance: float, current_speed: float, dpi: int) -> bool:
        """
        Display mouse odometer data based on current mode
        
        Args:
            total_distance: Total distance traveled (inches)
            session_distance: Distance this session (inches)
            current_speed: Current speed (inches/second)
            dpi: Current DPI setting
        
        Returns:
            True if successful, False otherwise
        """
        if not self.is_enabled():
            return False
        
        mode = self.display_modes[self.current_mode]
        
        if mode == "total_distance":
            line1 = f"Total: {total_distance:.1f}\""
            line2 = f"DPI: {dpi}"
        elif mode == "session_distance":
            line1 = f"Session: {session_distance:.1f}\""
            line2 = f"DPI: {dpi}"
        elif mode == "current_speed":
            line1 = f"Speed: {current_speed:.1f}\"/s"
            line2 = f"DPI: {dpi}"
        else:
            line1 = "Unknown Mode"
            line2 = "Press SELECT"
        
        return self.display_message(line1, line2)
    
    def display_status(self, status: str, details: str = "") -> bool:
        """
        Display system status
        
        Args:
            status: Main status message
            details: Additional details
        
        Returns:
            True if successful, False otherwise
        """
        if not self.is_enabled():
            return False
        
        return self.display_message(status, details)
    
    def cycle_display_mode(self) -> str:
        """
        Cycle to the next display mode
        
        Returns:
            Name of the new display mode
        """
        self.current_mode = (self.current_mode + 1) % len(self.display_modes)
        return self.display_modes[self.current_mode]
    
    def get_current_mode(self) -> str:
        """Get the current display mode"""
        return self.display_modes[self.current_mode]
    
    def set_display_mode(self, mode: str) -> bool:
        """
        Set a specific display mode
        
        Args:
            mode: Mode name ('total_distance', 'session_distance', 'current_speed')
        
        Returns:
            True if successful, False if mode not found
        """
        if mode in self.display_modes:
            self.current_mode = self.display_modes.index(mode)
            return True
        return False
    
    def is_button_pressed(self, button_name: str) -> bool:
        """
        Check if a specific button is pressed
        
        Args:
            button_name: Name of button ('SELECT', 'LEFT', 'UP', 'DOWN', 'RIGHT')
        
        Returns:
            True if button is pressed, False otherwise
        """
        if button_name not in self.buttons:
            return False
        
        try:
            # Button is pressed when value is False (pulled low)
            return not self.buttons[button_name].value
        except Exception as e:
            print(f"Error reading button {button_name}: {e}")
            return False
    
    def wait_for_button_release(self, button_name: str, timeout: float = 1.0) -> bool:
        """
        Wait for a button to be released
        
        Args:
            button_name: Name of button to wait for
            timeout: Maximum time to wait in seconds
        
        Returns:
            True if button was released, False if timeout
        """
        if button_name not in self.buttons:
            return False
        
        start_time = time.time()
        while self.is_button_pressed(button_name):
            if time.time() - start_time > timeout:
                return False
            time.sleep(0.01)
        return True
    
    def start_button_monitoring(self):
        """Start monitoring buttons in a separate thread"""
        if not self.is_enabled():
            return False
        
        if self.button_thread and self.button_thread.is_alive():
            self.stop_button_monitoring()
        
        self.running = True
        self.button_thread = threading.Thread(
            target=self._button_monitor_loop,
            daemon=True
        )
        self.button_thread.start()
        return True
    
    def stop_button_monitoring(self):
        """Stop button monitoring"""
        self.running = False
        if self.button_thread:
            self.button_thread.join(timeout=1.0)
    
    def _button_monitor_loop(self):
        """Internal button monitoring loop"""
        while self.running:
            try:
                # Check for SELECT button press to cycle modes
                if self.is_button_pressed("SELECT"):
                    old_mode = self.get_current_mode()
                    new_mode = self.cycle_display_mode()
                    print(f"Display mode changed: {old_mode} -> {new_mode}")
                    
                    # Wait for button release with debouncing
                    time.sleep(0.1)  # Debounce delay
                    while self.is_button_pressed("SELECT") and self.running:
                        time.sleep(0.01)
                    
                    # Trigger callback if set
                    if "SELECT" in self.button_callbacks:
                        self.button_callbacks["SELECT"](new_mode)
                
                # Check other buttons
                for button_name in ["LEFT", "UP", "DOWN", "RIGHT"]:
                    if self.is_button_pressed(button_name):
                        if button_name in self.button_callbacks:
                            self.button_callbacks[button_name]()
                        # Wait for button release with debouncing
                        time.sleep(0.1)
                        while self.is_button_pressed(button_name) and self.running:
                            time.sleep(0.01)
                
                time.sleep(0.02)  # Reduced delay for more responsive button detection
                
            except Exception as e:
                print(f"Error in button monitoring: {e}")
                time.sleep(0.1)
    
    def set_button_callback(self, button_name: str, callback: Callable):
        """
        Set a callback function for a button press
        
        Args:
            button_name: Name of button ('SELECT', 'LEFT', 'UP', 'DOWN', 'RIGHT')
            callback: Function to call when button is pressed
        """
        self.button_callbacks[button_name] = callback
    
    def clear(self) -> bool:
        """Clear the LCD display"""
        if not self.is_enabled():
            return False
        
        try:
            with self.lock:
                self.lcd.clear()
            return True
        except Exception as e:
            print(f"Failed to clear LCD: {e}")
            return False
    
    def turn_off(self) -> bool:
        """Turn off LCD backlight"""
        return self.set_backlight(False)
    
    def start_auto_update(self, update_callback, interval: float = 1.0):
        """
        Start automatic display updates
        
        Args:
            update_callback: Function that returns (total_distance, session_distance, speed, dpi) tuple
            interval: Update interval in seconds
        """
        if not self.is_enabled():
            return False
        
        if self.update_thread and self.update_thread.is_alive():
            self.stop_auto_update()
        
        self.running = True
        self.update_thread = threading.Thread(
            target=self._update_loop,
            args=(update_callback, interval),
            daemon=True
        )
        self.update_thread.start()
        return True
    
    def stop_auto_update(self):
        """Stop automatic display updates"""
        self.running = False
        if self.update_thread:
            self.update_thread.join(timeout=1.0)
    
    def _update_loop(self, update_callback, interval: float):
        """Internal update loop for automatic updates"""
        while self.running:
            try:
                # Get data from callback
                data = update_callback()
                if data and len(data) >= 4:
                    total_distance, session_distance, speed, dpi = data[:4]
                    self.display_mouse_data(total_distance, session_distance, speed, dpi)
                
                time.sleep(interval)
                
            except Exception as e:
                print(f"Error in LCD update loop: {e}")
                time.sleep(interval)
    
    def cleanup(self):
        """Clean up LCD resources"""
        self.stop_auto_update()
        self.stop_button_monitoring()
        if self.is_enabled():
            self.clear()
            self.turn_off()


# Example usage and testing
if __name__ == "__main__":
    # Test the LCD display
    lcd = LCDDisplay()
    
    if lcd.is_enabled():
        print("Testing LCD Display...")
        
        # Test basic functionality
        lcd.display_message("Mouse Odometer", "LCD Test")
        time.sleep(2)
        
        # Test mouse data display
        lcd.display_mouse_data(123.45, 67.89, 5.2, 800)
        time.sleep(2)
        
        # Test mode cycling
        print("Testing display mode cycling...")
        for i in range(6):  # Test cycling through all modes twice
            mode = lcd.cycle_display_mode()
            print(f"Current mode: {mode}")
            lcd.display_mouse_data(123.45, 67.89, 5.2, 800)
            time.sleep(1)
        
        # Test status display
        lcd.display_status("System Ready", "DPI: 800")
        time.sleep(2)
        
        # Test button monitoring
        print("Testing button monitoring (press SELECT to cycle modes)...")
        lcd.start_button_monitoring()
        
        # Set up callback for SELECT button
        def on_mode_change(new_mode):
            print(f"Mode changed to: {new_mode}")
            lcd.display_mouse_data(123.45, 67.89, 5.2, 800)
        
        lcd.set_button_callback("SELECT", on_mode_change)
        
        print("Press SELECT button to cycle modes (Ctrl+C to exit)")
        try:
            while True:
                time.sleep(0.1)
        except KeyboardInterrupt:
            print("\nStopping test...")
        
        # Clean up
        lcd.cleanup()
        print("LCD test completed")
    else:
        print("LCD display not available")