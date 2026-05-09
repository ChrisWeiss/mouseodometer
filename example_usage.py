#!/usr/bin/env python3
"""
Example usage of the MouseOdometer class
"""

import time

from mouse_odometer import MouseOdometer


def example_basic_usage():
    """Basic usage example."""
    print("Basic Mouse Odometer Example")
    print("=" * 30)

    odometer = MouseOdometer()
    odometer.start()


def example_custom_settings():
    """Example with custom CPI/DPI and calibration scale."""
    print("Custom Settings Example")
    print("=" * 25)

    odometer = MouseOdometer(dpi=1600, calibration_scale=1.0)

    print(f"Mouse CPI/DPI: {odometer.dpi}")
    print(f"calibration_scale: {odometer.calibration_scale}")
    print(f"Inches per count: {odometer.inches_per_count:.6f}")

    odometer.start()


def example_programmatic_usage():
    """Example of programmatic usage without real-time display."""
    print("Programmatic Usage Example")
    print("=" * 28)

    odometer = MouseOdometer(dpi=800, calibration_scale=1.0)
    odometer.is_running = True

    print("Simulating mouse movements...")

    positions = [(0, 0), (100, 0), (100, 100), (0, 100), (0, 0)]

    for i, (x, y) in enumerate(positions):
        if i > 0:
            odometer.on_move(x, y)
            time.sleep(0.1)
        else:
            odometer.last_position = (x, y)
            odometer.last_move_time = time.time()

    odometer.print_status()
    print("\nSimulation complete!")


if __name__ == "__main__":
    print("Mouse Odometer Examples")
    print("=" * 22)
    print("1. Basic usage")
    print("2. Custom settings")
    print("3. Programmatic usage")

    choice = input("\nSelect example (1-3): ").strip()

    if choice == "1":
        example_basic_usage()
    elif choice == "2":
        example_custom_settings()
    elif choice == "3":
        example_programmatic_usage()
    else:
        print("Invalid choice, running basic example...")
        example_basic_usage()
