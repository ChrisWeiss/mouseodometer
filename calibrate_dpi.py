#!/usr/bin/env python3
"""
Mouse DPI calibration using raw evdev REL events (matches headless Pi odometer).

Stops counting when you press ENTER after completing the measured stroke.
Updates [mouse] dpi in config.ini.

Copyright (c) 2025 Mouse Odometer Project
MIT License - see LICENSE file for details
"""

import configparser
import math
import os
import fcntl
import sys
import threading
import time
from typing import List, Optional

try:
    import evdev
except ImportError:
    evdev = None


def load_mouse_device_from_config(config_file: str) -> Optional[str]:
    """Return explicit /dev/input/eventN from config.ini if set."""
    if not os.path.isfile(config_file):
        return None
    cfg = configparser.ConfigParser()
    cfg.read(config_file)
    if not cfg.has_section("mouse"):
        return None
    dev = cfg.get("mouse", "device", fallback="null").strip()
    if not dev or dev.lower() == "null":
        return None
    return dev if os.path.exists(dev) else None


def discover_motion_devices() -> List[str]:
    """Pick evdev nodes that report REL_X + REL_Y (real mice), excluding HDMI etc."""
    if not evdev:
        return []
    out: List[str] = []
    for path in evdev.list_devices():
        try:
            d = evdev.InputDevice(path)
            rel = d.capabilities().get(evdev.ecodes.EV_REL, [])
            if evdev.ecodes.REL_X not in rel or evdev.ecodes.REL_Y not in rel:
                continue
            name = d.name.lower()
            if "hdmi" in name or "vc4" in name:
                continue
            if "keyboard" in name and "mouse" not in name:
                continue
            out.append(path)
        except OSError:
            continue
    return out


def open_devices(paths: List[str]):
    devices = []
    for path in paths:
        try:
            d = evdev.InputDevice(path)
            flags = fcntl.fcntl(d.fd, fcntl.F_GETFL)
            fcntl.fcntl(d.fd, fcntl.F_SETFL, flags | os.O_NONBLOCK)
            devices.append(d)
        except OSError:
            pass
    return devices


class MouseCalibrator:
    def __init__(self, config_file: str = "config.ini"):
        self.config_file = config_file
        self.distance_inches = 12.0
        self.total_movement = 0.0
        self.start_time: Optional[float] = None
        self.is_measuring = False

    def process_movement(self, dx: int, dy: int, axis: str) -> None:
        if not self.is_measuring:
            return
        if axis.lower() == "x":
            dy = 0
        elif axis.lower() == "y":
            dx = 0
        if dx == 0 and dy == 0:
            return
        distance = math.hypot(dx, dy)
        self.total_movement += distance
        elapsed = time.time() - (self.start_time or time.time())
        print(
            f"\rCounts: {self.total_movement:.0f}  ({elapsed:.1f}s)",
            end="",
            flush=True,
        )

    def _measure_loop_until_enter(self, axis: str, devices: List[evdev.InputDevice]) -> None:
        done = threading.Event()

        def wait_done():
            try:
                input(
                    "\n>>> Press ENTER when the stroke is complete "
                    "(hold the mouse still before pressing).\n"
                )
            finally:
                done.set()

        threading.Thread(target=wait_done, daemon=True).start()

        while not done.is_set():
            for dev in devices:
                try:
                    for event in dev.read():
                        if event.type != evdev.ecodes.EV_REL:
                            continue
                        if event.code == evdev.ecodes.REL_X:
                            self.process_movement(event.value, 0, axis)
                        elif event.code == evdev.ecodes.REL_Y:
                            self.process_movement(0, event.value, axis)
                except BlockingIOError:
                    pass
                except OSError:
                    pass
            time.sleep(0.001)

    def run_measurement(self, measurement_num: int, axis: str, device_paths: List[str]) -> Optional[float]:
        print(f"\n=== Measurement {measurement_num} ===")
        print(f"Move the mouse exactly {self.distance_inches:g}\" along the {axis.upper()}-axis.")
        print("Press ENTER when you are ready to start (then move immediately).")
        input()

        devices = open_devices(device_paths)
        if not devices:
            print("No input devices opened.")
            return None

        self.total_movement = 0.0
        self.start_time = time.time()
        self.is_measuring = True
        print(f"Go — complete a straight {self.distance_inches:g}\" move on the {axis.upper()}-axis.")

        try:
            self._measure_loop_until_enter(axis, devices)
        except KeyboardInterrupt:
            print("\nStopped.")
        finally:
            self.is_measuring = False
            for d in devices:
                try:
                    d.close()
                except OSError:
                    pass

        elapsed = time.time() - (self.start_time or time.time())
        print(f"\nMeasured: {self.total_movement:.0f} counts in {elapsed:.1f}s")

        if self.total_movement <= 0:
            print("No movement detected.")
            return None

        measured_dpi = self.total_movement / self.distance_inches
        print(f"Implied CPI (counts / inch): {measured_dpi:.0f}")
        return measured_dpi

    def run_calibration(self) -> None:
        print("Mouse CPI / DPI calibration (evdev, matches odometer)")
        print("=" * 50)

        explicit = load_mouse_device_from_config(self.config_file)
        if explicit:
            device_paths = [explicit]
            print(f"Using device from {self.config_file}: {explicit}")
        else:
            device_paths = discover_motion_devices()
            if not device_paths:
                print("No suitable mouse evdev devices found.")
                print("Set [mouse] device = /dev/input/eventN in config.ini and retry.")
                return
            print("Using devices:")
            for p in device_paths:
                try:
                    print(f"  {p} — {evdev.InputDevice(p).name}")
                except OSError:
                    print(f"  {p}")

        dist = input(f"Physical distance per stroke in inches [12]: ").strip()
        self.distance_inches = float(dist) if dist else 12.0

        print("Calibrate which axis?")
        print("  1 = X only  2 = Y only  3 = both (recommended)")
        choice = ""
        while choice not in ("1", "2", "3"):
            choice = input("Enter 1–3: ").strip()

        axes = ["x"] if choice == "1" else ["y"] if choice == "2" else ["x", "y"]
        all_measurements = {}

        for axis in axes:
            print(f"\n{'='* 60}\n{axis.upper()}-AXIS\n{'='* 60}")
            vals = []
            for i in range(1, 6):
                v = self.run_measurement(i, axis, device_paths)
                if v is not None:
                    vals.append(v)
                    print(f"Run {i}: {v:.0f} CPI")
            if vals:
                avg = sum(vals) / len(vals)
                all_measurements[axis] = {"measurements": vals, "average": avg}
                print(f"\n{axis.upper()} average CPI: {avg:.0f}  (min {min(vals):.0f}, max {max(vals):.0f})")
            else:
                print(f"\n{axis.upper()}-axis: no valid runs.")

        if all_measurements:
            self._update_config(all_measurements)

    def _update_config(self, measurements: dict) -> None:
        if "x" in measurements and "y" in measurements:
            recommended = int(round((measurements["x"]["average"] + measurements["y"]["average"]) / 2))
        elif "x" in measurements:
            recommended = int(round(measurements["x"]["average"]))
        elif "y" in measurements:
            recommended = int(round(measurements["y"]["average"]))
        else:
            return

        print(f"\n{'='* 60}\nRecommended dpi for config.ini: {recommended}\n{'='* 60}")

        cfg = configparser.ConfigParser()
        cfg.read(self.config_file)
        if not cfg.has_section("mouse"):
            cfg.add_section("mouse")
        old = cfg.getint("mouse", "dpi", fallback=1000)
        cfg.set("mouse", "dpi", str(recommended))
        if not cfg.has_option("mouse", "track_axis"):
            cfg.set("mouse", "track_axis", "both")
        if not cfg.has_option("mouse", "device"):
            cfg.set("mouse", "device", "null")

        with open(self.config_file, "w") as f:
            cfg.write(f)

        print(f"Updated {self.config_file}: dpi {old} -> {recommended}")
        print("Restart the odometer service:  sudo systemctl restart mouse-odometer.service")


def main():
    if not evdev:
        print("Install evdev:  sudo apt install python3-evdev")
        sys.exit(1)
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    cal = MouseCalibrator()
    try:
        cal.run_calibration()
    except KeyboardInterrupt:
        print("\nCancelled.")


if __name__ == "__main__":
    main()
