#!/bin/bash
# Run DPI calibration while the odometer service is stopped.
set -euo pipefail

SERVICE="${MOUSE_ODOMETER_SERVICE:-mouse-odometer.service}"
DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"

echo "This will stop ${SERVICE} so calibration owns the mouse input cleanly."
read -r -p "Continue? [y/N] " ok
case "$ok" in
  y|Y|yes|YES) ;;
  *) echo "Aborted."; exit 1 ;;
esac

sudo systemctl stop "${SERVICE}"
cleanup() {
  echo ""
  echo "Starting ${SERVICE}..."
  sudo systemctl start "${SERVICE}"
}
trap cleanup EXIT

echo ""
echo "Calibration running. When finished, the odometer service will start again."
echo ""
python3 calibrate_dpi.py
