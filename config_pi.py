#!/usr/bin/env python3
"""
Raspberry Pi specific configuration for Mouse Odometer
"""

import os
import platform
import subprocess
from typing import Dict, Any


class PiConfig:
    """Raspberry Pi specific configuration and optimizations."""
    
    def __init__(self):
        self.is_pi = self._detect_pi()
        self.optimizations = self._get_pi_optimizations()
    
    def _detect_pi(self) -> bool:
        """Detect if running on Raspberry Pi."""
        try:
            with open('/proc/cpuinfo', 'r') as f:
                cpuinfo = f.read()
                return 'Raspberry Pi' in cpuinfo or 'BCM' in cpuinfo
        except:
            return False
    
    def _get_pi_optimizations(self) -> Dict[str, Any]:
        """Get Pi-specific optimizations."""
        if not self.is_pi:
            return {}
        
        return {
            'thread_count': 1,  # Limit threads for Pi
            'memory_optimization': True,
        }
    
    def apply_optimizations(self):
        """Apply Pi-specific optimizations."""
        if not self.is_pi:
            return
        
        # Set environment variables for better Pi performance
        os.environ['OMP_NUM_THREADS'] = str(self.optimizations['thread_count'])
        os.environ['PYTHONUNBUFFERED'] = '1'
    
    def get_recommended_settings(self) -> Dict[str, Any]:
        """Get recommended settings for Pi."""
        return {
            'mouse_dpi': 1000,  # Default DPI for accurate tracking
            'update_interval': 0.1,  # Update frequency
        }
    
    def print_system_status(self):
        """Print system status for Pi."""
        print("Raspberry Pi System Status:")
        print("=" * 30)
        
        if not self.is_pi:
            print("Not running on Raspberry Pi")
            return
        
        # Check Python version
        version = platform.python_version()
        major, minor = map(int, version.split('.')[:2])
        python_ok = major >= 3 and minor >= 7
        
        # Check mouse detection
        mouse_ok = False
        try:
            result = subprocess.run(['lsusb'], capture_output=True, text=True)
            mouse_ok = 'mouse' in result.stdout.lower() or 'Mouse' in result.stdout
        except:
            pass
        
        # Check permissions
        permissions_ok = False
        try:
            import grp
            input_group = grp.getgrnam('input')
            import getpass
            current_user = getpass.getuser()
            permissions_ok = current_user in input_group.gr_mem
        except:
            pass
        
        print(f"Python Version: {'✓' if python_ok else '✗'} ({version})")
        print(f"Mouse Detected: {'✓' if mouse_ok else '✗'}")
        print(f"Input Permissions: {'✓' if permissions_ok else '✗'}")
        
        if not all([python_ok, mouse_ok, permissions_ok]):
            print("\n⚠️  Some requirements not met.")
            if not python_ok:
                print("  - Upgrade Python to 3.7+")
            if not mouse_ok:
                print("  - Connect a USB mouse")
            if not permissions_ok:
                print("  - Run: sudo usermod -a -G input $USER")
                print("  - Then logout and login again")
        else:
            print("\n✓ All requirements met!")


if __name__ == "__main__":
    config = PiConfig()
    config.print_system_status()
