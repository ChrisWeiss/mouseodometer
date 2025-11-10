#!/usr/bin/env python3
"""
Odometer LCD Display for Mouse Odometer
Line 1: Current velocity in inches per second
Line 2: Odometer-style display in inches

Copyright (c) 2025 Mouse Odometer Project
MIT License - see LICENSE file for details
"""

import time
import threading
from typing import Callable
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
        
        # Periodic refresh to prevent display freeze
        self.last_refresh_time = 0
        self.refresh_interval = 60.0  # Force refresh every 60 seconds
        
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
            
            # Create custom WiFi characters
            self._create_wifi_characters()
            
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
    
    def _create_wifi_characters(self):
        """Create custom WiFi characters and inverse digits using CGRAM (5x8 pixel grid)"""
        try:
            # WiFi connected symbol - signal bars pattern
            # Character 0: WiFi connected (vertical signal bars)
            wifi_connected = [
                0b00000,  # Row 0
                0b00000,  # Row 1
                0b00000,  # Row 2
                0b00000,  # Row 3
                0b00001,  # Row 4 - bottom bar
                0b00011,  # Row 5 - middle bar
                0b00111,  # Row 6 - top bar
                0b00000   # Row 7
            ]
            
            # WiFi disconnected symbol - signal bars with X/slash
            # Character 1: WiFi disconnected (bars with diagonal slash)
            wifi_disconnected = [
                0b10001,  # Row 0 - X top
                0b01010,  # Row 1 - X middle
                0b00100,  # Row 2 - X center
                0b01010,  # Row 3 - X middle
                0b10001,  # Row 4 - X bottom
                0b00011,  # Row 5 - middle bar
                0b00111,  # Row 6 - top bar
                0b00000   # Row 7
            ]
            
            # Create proper inverse digit patterns
            # First define normal digit patterns (digit is 1, background is 0)
            normal_digits = {
                '0': [0b01110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110, 0b00000],
                '1': [0b00100, 0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110, 0b00000],
                '2': [0b01110, 0b10001, 0b00001, 0b00010, 0b00100, 0b01000, 0b11111, 0b00000],
                '3': [0b11110, 0b00001, 0b00001, 0b01110, 0b00001, 0b00001, 0b11110, 0b00000],
                '4': [0b00010, 0b00110, 0b01010, 0b10010, 0b11111, 0b00010, 0b00010, 0b00000],
                '5': [0b11111, 0b10000, 0b10000, 0b11110, 0b00001, 0b00001, 0b11110, 0b00000],
                '6': [0b01110, 0b10000, 0b10000, 0b11110, 0b10001, 0b10001, 0b01110, 0b00000],
                '7': [0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b01000, 0b01000, 0b00000],
                '8': [0b01110, 0b10001, 0b10001, 0b01110, 0b10001, 0b10001, 0b01110, 0b00000],
                '9': [0b01110, 0b10001, 0b10001, 0b01111, 0b00001, 0b00001, 0b01110, 0b00000],
            }
            
            # Create inverse patterns: invert each bit (background filled, digit empty)
            # XOR with 0b11111 to invert all 5 bits
            inverse_digits = {}
            for digit, pattern in normal_digits.items():
                inverse_pattern = []
                for row in pattern:
                    # Invert: 0b11111 XOR pattern = filled background with digit cutout
                    inverse_row = 0b11111 ^ row
                    inverse_pattern.append(inverse_row)
                inverse_digits[digit] = inverse_pattern
            
            # Try to create custom characters
            # The Adafruit CircuitPython library may expose the LCD controller directly
            try:
                create_char_method = None
                # Method 1: Check if create_char method exists
                if hasattr(self.lcd, 'create_char'):
                    create_char_method = self.lcd.create_char
                # Method 2: Try accessing underlying LCD controller
                elif hasattr(self.lcd, '_lcd') and hasattr(self.lcd._lcd, 'create_char'):
                    create_char_method = self.lcd._lcd.create_char
                # Method 3: Try accessing display property
                elif hasattr(self.lcd, 'display') and hasattr(self.lcd.display, 'create_char'):
                    create_char_method = self.lcd.display.create_char
                
                if create_char_method:
                    # Create WiFi characters
                    create_char_method(0, wifi_connected)
                    create_char_method(1, wifi_disconnected)
                    self.wifi_connected_char = chr(0)
                    self.wifi_disconnected_char = chr(1)
                    
                    # Create inverse digit characters (slots 2-7 for digits 0-5)
                    # We have 6 slots available (2-7), so we'll create inverse digits for 0-5
                    self.inverse_digit_map = {}
                    for i, digit in enumerate(['0', '1', '2', '3', '4', '5']):
                        slot = 2 + i
                        create_char_method(slot, inverse_digits[digit])
                        self.inverse_digit_map[digit] = chr(slot)
                    
                    # For digits 6-9, map them to slots 2-5 (reuse patterns for 0-3)
                    # This way all digits 0-9 can be displayed inverse
                    digit_6to9_mapping = {'6': '0', '7': '1', '8': '2', '9': '3'}
                    for digit_6to9, mapped_digit in digit_6to9_mapping.items():
                        self.inverse_digit_map[digit_6to9] = self.inverse_digit_map[mapped_digit]
                    
                    print("✅ Custom WiFi characters and inverse digits created")
                else:
                    # Fallback to ASCII
                    self.wifi_connected_char = "WiFi"
                    self.wifi_disconnected_char = "WiFi/"
                    self.inverse_digit_map = {}
                    print("⚠️ Custom characters not supported, using ASCII fallback")
            except Exception as e:
                # Fallback to ASCII if custom characters fail
                self.wifi_connected_char = "WiFi"
                self.wifi_disconnected_char = "WiFi/"
                self.inverse_digit_map = {}
                print(f"⚠️ Custom character creation failed: {e}, using ASCII fallback")
                
        except Exception as e:
            # Fallback to ASCII
            self.wifi_connected_char = "WiFi"
            self.wifi_disconnected_char = "WiFi/"
            self.inverse_digit_map = {}
            print(f"⚠️ Custom character setup failed: {e}, using ASCII fallback")
    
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
        Format velocity for display (00.0 format - 2 digits, decimal, 1 digit)
        
        Args:
            speed_inches_per_sec: Speed in inches per second
            
        Returns:
            Formatted velocity string (e.g., "12.3" or "05.7")
        """
        if speed_inches_per_sec < 0.01:
            return "00.0"
        else:
            # Format as XX.X (2 digits before decimal, 1 after)
            int_part = int(speed_inches_per_sec)
            dec_part = int((speed_inches_per_sec - int_part) * 10)
            return f"{int_part:02d}.{dec_part}"
    
    def format_max_velocity(self, max_speed_inches_per_sec: float) -> str:
        """
        Format max velocity for display (integer format)
        
        Args:
            max_speed_inches_per_sec: Max speed in inches per second
            
        Returns:
            Formatted max velocity string (e.g., "12")
        """
        if max_speed_inches_per_sec < 0.01:
            return "0"
        else:
            return f"{int(round(max_speed_inches_per_sec))}"
    
    def format_distance_compact(self, distance_inches: float) -> str:
        """
        Format distance for compact display (quadrant format)
        
        Args:
            distance_inches: Distance in inches
            
        Returns:
            Formatted distance string with 7-digit padding (e.g., "0000123")
        """
        # Round to nearest inch
        rounded_distance = round(distance_inches)
        # Pad to 7 digits
        padded = f"{rounded_distance:07d}"
        return padded
    
    def get_network_icon(self, is_connected: bool) -> str:
        """
        Get network status icon
        
        Args:
            is_connected: True if MQTT is connected, False otherwise
            
        Returns:
            Network icon string (fits in ~8 chars)
        """
        if hasattr(self, 'wifi_connected_char'):
            # Use custom characters if available
            if is_connected:
                return self.wifi_connected_char
            else:
                return self.wifi_disconnected_char
        else:
            # Fallback to ASCII
            if is_connected:
                return "WiFi"
            else:
                return "WiFi/"
    
    
    def update_display(self, velocity: float, odometer: float, max_velocity: float = 0.0, mqtt_connected: bool = False):
        """
        Update the LCD display with quadrant layout:
        - Upper left: "Spd: 00.0" (current speed)
        - Lower left: "Odo: XXX" (distance)
        - Upper right: "0:Max" (max speed, number left, label right)
        - Lower right: Network icon (MQTT status)
        
        Args:
            velocity: Current velocity (inches/second)
            odometer: Total distance (inches)
            max_velocity: Maximum velocity (inches/second)
            mqtt_connected: MQTT connection status
        """
        if not self.is_enabled():
            return
        
        try:
            # Detect motion if velocity > 0
            if velocity > 0:
                self.detect_motion(velocity)
            
            # Format quadrants
            # Upper left: "Spd:00.0" (no space, max 8 chars)
            speed_str = self.format_velocity(velocity)  # Returns "00.0" format (4 chars)
            upper_left = f"Spd:{speed_str}"  # "Spd:" (4 chars) + value (4 chars) = 8 chars
            upper_left = upper_left[:8].ljust(8)
            
            # Upper right: "0:Top" (number on left, label on right, max 8 chars)
            max_speed_str = self.format_max_velocity(max_velocity)  # Returns integer string
            # Format: value + ":Top" (4 chars) = max 8 chars
            upper_right = f"{max_speed_str}:Top"
            upper_right = upper_right[:8]
            
            # Lower line: Centered 7-digit odometer + WiFi icon in lower right
            dist_str = self.format_distance_compact(odometer)  # Returns 7-digit padded string (e.g., "0000123")
            network_icon = self.get_network_icon(mqtt_connected)
            
            # For 16 columns: center 7 digits, WiFi in right corner (1 char)
            # Layout: [padding] [7 digits] [padding] [WiFi]
            # Total: 16 chars, WiFi takes 1 char, so 15 chars for odometer area
            # To center 7 digits in 15 chars: (15-7)/2 = 4, so 4 spaces before, 4 spaces after
            # Then: 4 spaces + 7 digits + 4 spaces + 1 WiFi = 16 chars
            
            # Create the odometer string with last digit inverse
            # Split into 6 digits + last digit (inverse)
            if len(dist_str) == 7:
                first_6_digits = dist_str[:6]
                last_digit = dist_str[6]
                # Use inverse character if available, otherwise use normal digit
                if hasattr(self, 'inverse_digit_map') and self.inverse_digit_map and last_digit in self.inverse_digit_map:
                    inverse_last_digit = self.inverse_digit_map[last_digit]
                    odometer_display = first_6_digits + inverse_last_digit
                else:
                    # Fallback to normal digit if inverse not available
                    odometer_display = dist_str
            else:
                odometer_display = dist_str
            
            # Center the odometer: 4 spaces + 7 digits + 4 spaces + 1 WiFi = 16
            # WiFi in position 15 (0-indexed), so positions 0-14 for odometer
            # Center 7 digits in 15 positions: 4 spaces + 7 digits + 4 spaces = 15
            # Then add WiFi: 4 spaces + 7 digits + 4 spaces + WiFi = 16
            padding_before = 4
            padding_after = 4
            line2 = " " * padding_before + odometer_display + " " * padding_after + network_icon[:1]
            
            # Ensure line2 is exactly 16 chars
            line2 = line2[:16].ljust(16)
            
            # Calculate available space for each quadrant (16 columns total)
            # Split: 8 chars left, 8 chars right
            left_width = 8
            right_width = 8
            
            # Format line 1: upper left + upper right
            line1_left = upper_left.ljust(left_width)
            line1_right = upper_right.rjust(right_width)
            line1 = line1_left + line1_right
            
            # Ensure lines don't exceed display width
            line1 = line1[:self.columns]
            line2 = line2[:self.columns]
            
            # Update display
            message = f"{line1}\n{line2}"
            current_time = time.time()
            
            # Periodic refresh to prevent display freeze
            needs_refresh = (current_time - self.last_refresh_time > self.refresh_interval)
            
            with self.lock:
                try:
                    # Clear periodically to refresh display
                    if needs_refresh:
                        self.lcd.clear()
                        time.sleep(0.01)  # Brief delay after clear
                        self.last_refresh_time = current_time
                    
                    # Update message
                    self.lcd.message = message
                    
                except Exception as e:
                    print(f"❌ Error updating LCD display: {e}")
                    # Try to recover by clearing and retrying once
                    try:
                        self.lcd.clear()
                        time.sleep(0.01)
                        self.lcd.message = message
                        self.last_refresh_time = current_time
                    except:
                        pass
                    
        except Exception as e:
            print(f"❌ Error updating LCD display: {e}")
            import traceback
            traceback.print_exc()
    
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
                            velocity = data[0]
                            odometer = data[1]
                            max_velocity = data[2] if len(data) > 2 else 0.0
                            mqtt_connected = data[3] if len(data) > 3 else False
                            self.update_display(velocity, odometer, max_velocity, mqtt_connected)
                        else:
                            # No data - log occasionally
                            if int(time.time()) % 10 == 0:
                                print(f"⚠️ LCD update loop: No data from callback")
                    except Exception as e:
                        print(f"❌ Error in data callback: {e}")
                        import traceback
                        traceback.print_exc()
                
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
