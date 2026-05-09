#!/usr/bin/env python3
"""
Mouse Odometer - Track USB HID mouse movement and calculate distance traveled.

This application reads mouse movement events and calculates the total distance
the mouse has moved in reported counts (as "pixels") and real-world units
using mouse CPI (DPI) and an optional calibration scale.
"""

import math
import queue
import sys
import time
import warnings
from typing import List, Optional, Tuple

from pynput import mouse
from pynput.mouse import Button


class MouseOdometer:
    """Track mouse movement and calculate distance traveled."""

    def __init__(
        self,
        dpi: int = 800,
        *,
        calibration_scale: float = 1.0,
        screen_dpi: Optional[float] = None,
    ):
        """
        Initialize the mouse odometer.

        Args:
            dpi: Mouse CPI/DPI (counts per inch) for physical distance conversion.
            calibration_scale: Multiply physical inches (e.g. wheel slip); default 1.0.
            screen_dpi: Deprecated. Ignored; was previously used incorrectly for
                inches. Pass None (default). If set, a DeprecationWarning is issued.
        """
        if screen_dpi is not None:
            warnings.warn(
                "screen_dpi is deprecated and ignored; inches use dpi and "
                "calibration_scale only.",
                DeprecationWarning,
                stacklevel=2,
            )
        if dpi <= 0:
            raise ValueError("dpi must be positive")
        if calibration_scale <= 0:
            raise ValueError("calibration_scale must be positive")

        self.dpi = dpi
        self.calibration_scale = calibration_scale
        self.total_x_movement = 0.0
        self.total_y_movement = 0.0
        self.total_distance_pixels = 0.0
        self.total_distance_inches = 0.0
        self.start_time = time.time()
        self.last_position: Optional[Tuple[int, int]] = None
        self.last_move_time: Optional[float] = None
        self.is_running = False

        self.current_speed_pixels_per_sec = 0.0
        self.current_speed_inches_per_sec = 0.0
        self.max_speed_pixels_per_sec = 0.0
        self.max_speed_inches_per_sec = 0.0

        # Physical inches per one count of reported movement: (1/dpi) * scale
        self.inches_per_count = calibration_scale / float(dpi)

    def on_move(self, x: int, y: int) -> None:
        """Handle mouse movement events."""
        if not self.is_running:
            return

        current_position = (x, y)
        current_time = time.time()

        if self.last_position is not None and self.last_move_time is not None:
            dx = x - self.last_position[0]
            dy = y - self.last_position[1]
            dt = current_time - self.last_move_time

            self.total_x_movement += abs(dx)
            self.total_y_movement += abs(dy)

            distance = math.hypot(dx, dy)
            self.total_distance_pixels += distance
            self.total_distance_inches += distance * self.inches_per_count

            if dt > 0:
                self.current_speed_pixels_per_sec = distance / dt
                self.current_speed_inches_per_sec = (
                    self.current_speed_pixels_per_sec * self.inches_per_count
                )

                if self.current_speed_pixels_per_sec > self.max_speed_pixels_per_sec:
                    self.max_speed_pixels_per_sec = self.current_speed_pixels_per_sec
                    self.max_speed_inches_per_sec = self.current_speed_inches_per_sec

            self.print_status()

        self.last_position = current_position
        self.last_move_time = current_time

    def print_status(self) -> None:
        """Print current odometer status."""
        elapsed_time = time.time() - self.start_time

        print(
            f"\rMouse Odometer - X: {self.total_x_movement:.1f}px, "
            f"Y: {self.total_y_movement:.1f}px, "
            f"Total: {self.total_distance_pixels:.1f}px "
            f"({self.total_distance_inches:.2f}\"), "
            f"Speed: {self.current_speed_pixels_per_sec:.1f}px/s "
            f"({self.current_speed_inches_per_sec:.2f}\"/s), "
            f"Time: {elapsed_time:.1f}s",
            end="",
            flush=True,
        )

    def start(self) -> None:
        """Start tracking mouse movement."""
        print("Mouse Odometer Started!")
        print("Move your mouse to see distance tracking.")
        print("Press Ctrl+C to stop and see final results.")
        print("-" * 60)

        self.is_running = True
        self.start_time = time.time()

        with mouse.Listener(on_move=self.on_move) as listener:
            try:
                listener.join()
            except KeyboardInterrupt:
                self.stop()

    def stop(self) -> None:
        """Stop tracking and display final results."""
        self.is_running = False
        elapsed_time = time.time() - self.start_time

        print("\n\n" + "=" * 60)
        print("FINAL RESULTS")
        print("=" * 60)
        print(f"Total X Movement: {self.total_x_movement:.1f} counts")
        print(f"Total Y Movement: {self.total_y_movement:.1f} counts")
        print(f"Total Distance: {self.total_distance_pixels:.1f} counts")
        print(f"Total Distance: {self.total_distance_inches:.2f} inches")
        print(f"Total Distance: {self.total_distance_inches * 2.54:.2f} cm")
        print(f"Tracking Time: {elapsed_time:.1f} seconds")

        if elapsed_time > 0:
            avg_speed_pixels = self.total_distance_pixels / elapsed_time
            avg_speed_inches = self.total_distance_inches / elapsed_time
            print(
                f"Average Speed: {avg_speed_pixels:.1f} counts/s "
                f"({avg_speed_inches:.2f}\"/s)"
            )

        print(
            f"Maximum Speed: {self.max_speed_pixels_per_sec:.1f} counts/s "
            f"({self.max_speed_inches_per_sec:.2f}\"/s)"
        )
        print(
            f"Current Speed: {self.current_speed_pixels_per_sec:.1f} counts/s "
            f"({self.current_speed_inches_per_sec:.2f}\"/s)"
        )

        print("=" * 60)

    def reset(self) -> None:
        """Reset all counters."""
        self.total_x_movement = 0.0
        self.total_y_movement = 0.0
        self.total_distance_pixels = 0.0
        self.total_distance_inches = 0.0
        self.start_time = time.time()
        self.last_position = None
        self.last_move_time = None

        self.current_speed_pixels_per_sec = 0.0
        self.current_speed_inches_per_sec = 0.0
        self.max_speed_pixels_per_sec = 0.0
        self.max_speed_inches_per_sec = 0.0

        print("Odometer reset!")


def run_click_calibration() -> None:
    """
    Interactive calibration: hold left button while moving a known distance,
    release to finish each run. Estimates calibration_scale for the given dpi.
    """
    print("Click-gated calibration (pynput)")
    print("=" * 50)
    print("Hold LEFT button while moving the measured distance; release when done.")
    print("Calibrates calibration_scale for your nominal CPI (dpi).\n")

    try:
        dpi_in = input("Nominal mouse CPI/DPI (e.g. 800 or 3200) [800]: ").strip()
        dpi_nom = int(dpi_in) if dpi_in else 800
    except ValueError:
        dpi_nom = 800
        print("Invalid DPI, using 800")

    if dpi_nom <= 0:
        print("dpi must be positive.")
        return

    try:
        dist_in = input("Known physical distance per run (inches) [12]: ").strip()
        known_inches = float(dist_in) if dist_in else 12.0
    except ValueError:
        known_inches = 12.0
        print("Invalid distance, using 12")

    if known_inches <= 0:
        print("distance must be positive.")
        return

    try:
        n_in = input("Number of runs to average [5]: ").strip()
        n_runs = int(n_in) if n_in else 5
    except ValueError:
        n_runs = 5

    if n_runs < 1:
        print("Need at least one run.")
        return

    scale_results: List[float] = []
    count_runs: List[float] = []
    done_queue: queue.Queue = queue.Queue()
    state = {
        "accumulating": False,
        "segment_distance": 0.0,
        "last_position": None,
    }

    def on_move(x: int, y: int) -> None:
        if not state["accumulating"]:
            return
        last = state["last_position"]
        if last is not None:
            dx = x - last[0]
            dy = y - last[1]
            state["segment_distance"] += math.hypot(dx, dy)
        state["last_position"] = (x, y)

    def on_click(x: int, y: int, button: Button, pressed: bool) -> None:
        if button != Button.left:
            return
        if pressed:
            state["accumulating"] = True
            state["segment_distance"] = 0.0
            state["last_position"] = (x, y)
        else:
            if state["accumulating"]:
                done_queue.put(state["segment_distance"])
            state["accumulating"] = False
            state["last_position"] = None

    print("\nStarting listener. Complete each run when prompted.\n")
    listener = mouse.Listener(on_move=on_move, on_click=on_click)
    listener.start()

    try:
        for i in range(1, n_runs + 1):
            print(
                f"--- Run {i}/{n_runs}: hold LEFT, move exactly {known_inches:g}\", "
                "then release ---"
            )
            counts = float(done_queue.get())
            if counts <= 0:
                print("No movement recorded; skip.")
                continue
            reported_in = counts / float(dpi_nom)
            scale_run = known_inches / reported_in
            scale_results.append(scale_run)
            count_runs.append(counts)
            print(
                f"  Counts: {counts:.0f}  → implied scale: {scale_run:.4f} "
                f"(reported {reported_in:.3f}\" at nominal dpi)\n"
            )
    except KeyboardInterrupt:
        print("\nCalibration interrupted.")
    finally:
        listener.stop()

    if not scale_results:
        print("No valid runs.")
        return

    mean_scale = sum(scale_results) / len(scale_results)
    mean_counts = sum(count_runs) / len(count_runs)
    effective_dpi = mean_counts / known_inches
    print("=" * 50)
    print(
        f"Mean calibration_scale: {mean_scale:.4f}  (from {len(scale_results)} run(s))"
    )
    print(f"Use: MouseOdometer(dpi={dpi_nom}, calibration_scale={mean_scale:.4f})")
    print(
        f"Alternative: single CPI ≈ {effective_dpi:.0f} "
        f"(mean counts {mean_counts:.0f} / {known_inches:g} in)"
    )
    print("=" * 50)


def main() -> None:
    """Main application entry point."""
    if len(sys.argv) > 1 and sys.argv[1] in ("--calibrate", "-c"):
        run_click_calibration()
        return

    print("Mouse Odometer - USB HID Mouse Movement Tracker")
    print("=" * 50)
    print("Tip: python mouse_odometer.py --calibrate  for click-gated calibration\n")

    try:
        dpi_input = input("Enter mouse CPI/DPI (default 800): ").strip()
        dpi = int(dpi_input) if dpi_input else 800
    except ValueError:
        dpi = 800
        print("Invalid DPI, using default 800")

    try:
        scale_in = input("Enter calibration scale (default 1.0): ").strip()
        calibration_scale = float(scale_in) if scale_in else 1.0
    except ValueError:
        calibration_scale = 1.0
        print("Invalid calibration scale, using 1.0")

    try:
        odometer = MouseOdometer(dpi=dpi, calibration_scale=calibration_scale)
    except ValueError as e:
        print(f"Error: {e}")
        return

    odometer.start()


if __name__ == "__main__":
    main()
