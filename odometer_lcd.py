#!/usr/bin/env python3
"""
Odometer LCD Display for Mouse Odometer
Line 1: Current velocity in inches per second
Line 2: Odometer-style display in inches
"""

import time
import threading
from typing import Optional, Callable
import board
import busio
import adafruit_character_lcd.character_lcd_rgb_i2c as character_lcd


class OdometerLCD:
    """Odometer LCD display for Mouse Odometer"""
    
    def __init__(self, columns: int = 16, rows: int = 2):
        """
        Initialize odometer LCD display
        
        Args:
            columns: Number of LCD columns (default: 16)
            rows: Number of LCD rows (default: 2)
        """
        self.columns = columns
        self.rows = rows
        self.lcd = None
        self.enabled = False
        
        # Motion detection settings
        self.motion_timeout = 5.0  # Seconds to keep backlight on after motion
        self.last_motion_time = 0
        self.backlight_on = False
        
        # Update thread
        self.update_thread = None
        self.running = False
        self.lock = threading.Lock()
        
        # Data callbacks
        self.data_callback = None
        
        self._initialize_display()
    
    def _initialize_display(self) -> bool:
        """Initialize the LCD display hardware"""
        try:
            # Initialize I2C bus
            i2c = busio.I2C(board.SCL, board.SDA)
            
            # Initialize the LCD
            self.lcd = character_lcd.Character_LCD_RGB_I2C(
                i2c, self.columns, self.rows
            )
            
            # Set initial state - backlight off
            self.lcd.clear()
            self.lcd.color = [0, 0, 0]  # Backlight off
            self.lcd.message = "Mouse Odometer\nWaiting for motion..."
            
            self.enabled = True
            print("✅ Odometer LCD Display initialized successfully")
            return True
            
        except Exception as e:
            print(f"❌ Failed to initialize LCD display: {e}")
            self.enabled = False
            return False
    
    def is_enabled(self) -> bool:
        """Check if LCD display is enabled and working"""
        return self.enabled and self.lcd is not None
    
    def set_motion_timeout(self, timeout: float):
        """
        Set how long to keep backlight on after motion stops
        
        Args:
            timeout: Time in seconds to keep backlight on
        """
        self.motion_timeout = timeout
    
    def detect_motion(self, speed: float = 0.0):
        """
        Call this when mouse motion is detected
        
        Args:
            speed: Current mouse speed (inches/second)
        """
        if not self.is_enabled():
            return
        
        current_time = time.time()
        self.last_motion_time = current_time
        
        # Turn on backlight if it's off
        if not self.backlight_on:
            with self.lock:
                self.lcd.color = [100, 100, 100]  # White backlight
                self.backlight_on = True
            print("🖱️ Motion detected - LCD backlight ON")
    
    def format_odometer(self, distance_inches: float) -> str:
        """
        Format distance as odometer display (rounded to nearest inch)
        
        Args:
            distance_inches: Distance in inches
            
        Returns:
            Formatted odometer string (e.g., "123 in")
        """
        # Round to nearest inch
        rounded_distance = round(distance_inches)
        
        # Format as odometer: "123 in"
        return f"{rounded_distance} in"
    
    def format_velocity(self, speed_inches_per_sec: float) -> str:
        """
        Format velocity for display
        
        Args:
            speed_inches_per_sec: Speed in inches per second
            
        Returns:
            Formatted velocity string (e.g., "12.34 in/s")
        """
        if speed_inches_per_sec < 0.01:
            return "0.00 in/s"
        elif speed_inches_per_sec < 10:
            return f"{speed_inches_per_sec:.2f} in/s"
        elif speed_inches_per_sec < 100:
            return f"{speed_inches_per_sec:.1f} in/s"
        else:
            return f"{speed_inches_per_sec:.0f} in/s"
    
    def update_display(self, velocity: float, odometer: float):
        """
        Update the LCD display with velocity and odometer
        
        Args:
            velocity: Current velocity (inches/second)
            odometer: Total distance (inches)
        """
        if not self.is_enabled():
            return
        
        # Detect motion if velocity > 0
        if velocity > 0:
            self.detect_motion(velocity)
        
        # Format display lines
        line1 = f"Speed: {self.format_velocity(velocity)}"
        line2 = f"Dist: {self.format_odometer(odometer)}"
        
        # Truncate to fit display
        line1 = line1[:self.columns]
        line2 = line2[:self.columns]
        
        # Update display
        with self.lock:
            self.lcd.message = f"{line1}\n{line2}"
    
    def start_auto_update(self, data_callback: Callable, update_interval: float = 0.05):
        """
        Start automatic display updates
        
        Args:
            data_callback: Function that returns (velocity, odometer)
            update_interval: Update interval in seconds
        """
        if not self.is_enabled():
            return False
        
        if self.update_thread and self.update_thread.is_alive():
            self.stop_auto_update()
        
        self.data_callback = data_callback
        self.running = True
        self.update_thread = threading.Thread(
            target=self._update_loop,
            args=(update_interval,),
            daemon=True
        )
        self.update_thread.start()
        print("✅ Odometer LCD auto-update started")
        return True
    
    def stop_auto_update(self):
        """Stop automatic display updates"""
        self.running = False
        if self.update_thread:
            self.update_thread.join(timeout=1.0)
        print("✅ Odometer LCD auto-update stopped")
    
    def _update_loop(self, update_interval: float):
        """Internal update loop for automatic updates"""
        while self.running:
            try:
                # Check if backlight should turn off
                current_time = time.time()
                if (self.backlight_on and 
                    current_time - self.last_motion_time > self.motion_timeout):
                    
                    with self.lock:
                        self.lcd.color = [0, 0, 0]  # Turn off backlight
                        self.backlight_on = False
                    print("💤 No motion detected - LCD backlight OFF")
                
                # Update display if we have data
                if self.data_callback:
                    try:
                        data = self.data_callback()
                        if data and len(data) >= 2:
                            velocity, odometer = data[:2]
                            self.update_display(velocity, odometer)
                    except Exception as e:
                        print(f"❌ Error in data callback: {e}")
                
                time.sleep(update_interval)
                
            except Exception as e:
                print(f"❌ Error in LCD update loop: {e}")
                time.sleep(update_interval)
    
    def display_message(self, line1: str, line2: str = "", force_backlight: bool = False):
        """
        Display a custom message
        
        Args:
            line1: First line text
            line2: Second line text (optional)
            force_backlight: Force backlight on for this message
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
                
                # Turn on backlight if forced
                if force_backlight:
                    self.lcd.color = [100, 100, 100]  # White backlight
                    self.backlight_on = True
                    self.last_motion_time = time.time()
                
            return True
            
        except Exception as e:
            print(f"❌ Failed to display message: {e}")
            return False
    
    def clear(self) -> bool:
        """Clear the LCD display"""
        if not self.is_enabled():
            return False
        
        try:
            with self.lock:
                self.lcd.clear()
            return True
        except Exception as e:
            print(f"❌ Failed to clear LCD: {e}")
            return False
    
    def cleanup(self):
        """Clean up LCD resources"""
        self.stop_auto_update()
        if self.is_enabled():
            self.clear()
            with self.lock:
                self.lcd.color = [0, 0, 0]  # Turn off backlight
        print("✅ Odometer LCD cleaned up")


# Example usage and testing
if __name__ == "__main__":
    # Test the odometer LCD display
    lcd = OdometerLCD()
    
    if lcd.is_enabled():
        print("Testing Odometer LCD Display...")
        
        # Test basic functionality
        lcd.display_message("Mouse Odometer", "Odometer Test", force_backlight=True)
        time.sleep(2)
        
        # Test velocity and odometer display
        print("Testing velocity and odometer display...")
        lcd.update_display(12.34, 123.45)  # Speed: 12.34 in/s, Distance: 123.45 in
        time.sleep(3)
        
        # Test with different values
        lcd.update_display(0.05, 1234.56)  # Slow speed, longer distance
        time.sleep(3)
        
        # Test with high values
        lcd.update_display(45.67, 12345.67)  # Fast speed, very long distance
        time.sleep(3)
        
        # Test motion timeout
        print("Testing motion timeout...")
        lcd.set_motion_timeout(2.0)  # 2 second timeout
        lcd.detect_motion(0.0)  # No motion
        time.sleep(3)
        
        # Clean up
        lcd.cleanup()
        print("✅ Odometer LCD test completed")
    else:
        print("❌ Odometer LCD display not available")
