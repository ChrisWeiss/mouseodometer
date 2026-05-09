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
            'disable_unused_features': True,
            'low_power_mode': True,
            'gpu_memory_split': 16,  # MB
        }
    
    def apply_optimizations(self):
        """Apply Pi-specific optimizations."""
        if not self.is_pi:
            return
        
        # Set environment variables for better Pi performance
        os.environ['OMP_NUM_THREADS'] = str(self.optimizations['thread_count'])
        os.environ['PYTHONUNBUFFERED'] = '1'
        
        # Disable unnecessary features
        if self.optimizations['disable_unused_features']:
            os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
    
    def get_recommended_settings(self) -> Dict[str, Any]:
        """Get recommended settings for Pi."""
        return {
            # Effective CPI for your mouse (calibrate on the Pi for accuracy).
            'mouse_dpi': 800,
            'calibration_scale': 1.0,
            'update_interval': 0.1,
            'enable_gpu_acceleration': False,
            'memory_limit_mb': 512,
        }
    
    def check_system_requirements(self) -> Dict[str, bool]:
        """Check if Pi meets system requirements."""
        requirements = {
            'python_version_ok': self._check_python_version(),
            'memory_ok': self._check_memory(),
            'disk_space_ok': self._check_disk_space(),
            'mouse_detected': self._check_mouse(),
            'permissions_ok': self._check_permissions(),
        }
        return requirements
    
    def _check_python_version(self) -> bool:
        """Check Python version."""
        version = platform.python_version()
        major, minor = map(int, version.split('.')[:2])
        return major >= 3 and minor >= 7
    
    def _check_memory(self) -> bool:
        """Check available memory."""
        try:
            with open('/proc/meminfo', 'r') as f:
                for line in f:
                    if line.startswith('MemAvailable:'):
                        available_kb = int(line.split()[1])
                        return available_kb > 100000  # 100MB minimum
        except:
            pass
        return True  # Assume OK if can't check
    
    def _check_disk_space(self) -> bool:
        """Check available disk space."""
        try:
            result = subprocess.run(['df', '/'], capture_output=True, text=True)
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                if len(lines) > 1:
                    parts = lines[1].split()
                    if len(parts) >= 4:
                        available_kb = int(parts[3])
                        return available_kb > 500000  # 500MB minimum
        except:
            pass
        return True  # Assume OK if can't check
    
    def _check_mouse(self) -> bool:
        """Check if mouse is detected."""
        try:
            result = subprocess.run(['lsusb'], capture_output=True, text=True)
            return 'mouse' in result.stdout.lower() or 'Mouse' in result.stdout
        except:
            return False
    
    def _check_permissions(self) -> bool:
        """Check if user has input permissions."""
        try:
            import grp
            input_group = grp.getgrnam('input')
            import getpass
            current_user = getpass.getuser()
            return current_user in input_group.gr_mem
        except:
            return False
    
    def print_system_status(self):
        """Print system status for Pi."""
        print("Raspberry Pi System Status:")
        print("=" * 30)
        
        if not self.is_pi:
            print("Not running on Raspberry Pi")
            return
        
        requirements = self.check_system_requirements()
        
        print(f"Python Version: {'✓' if requirements['python_version_ok'] else '✗'}")
        print(f"Memory Available: {'✓' if requirements['memory_ok'] else '✗'}")
        print(f"Disk Space: {'✓' if requirements['disk_space_ok'] else '✗'}")
        print(f"Mouse Detected: {'✓' if requirements['mouse_detected'] else '✗'}")
        print(f"Input Permissions: {'✓' if requirements['permissions_ok'] else '✗'}")
        
        if not all(requirements.values()):
            print("\n⚠️  Some requirements not met. See troubleshooting section.")
        else:
            print("\n✓ All requirements met!")


if __name__ == "__main__":
    config = PiConfig()
    config.print_system_status()
