"""Fake robot: simulates telemetry and writes it to /data/status.json every second."""

import json
import os
import random
import signal
import sys
import time
from datetime import datetime

ROBOT_NAME = os.environ.get("ROBOT_NAME", "unnamed-robot")
DATA_DIR = "/data"
STATUS_FILE = os.path.join(DATA_DIR, "status.json")


def stop(signum, frame):
    # Without a handler, Python running as PID 1 ignores SIGTERM and
    # `docker compose stop` has to wait 10 s and then kill it.
    print(f"{ROBOT_NAME}: received signal {signum}, shutting down")
    sys.exit(0)


def load_battery():
    # The volume outlives the container, so continue from the last known state
    try:
        with open(STATUS_FILE) as f:
            return float(json.load(f)["battery"])
    except (OSError, ValueError, KeyError):
        return 100.0


def write_status(status):
    # Write to a temporary file first and then rename it, so the dashboard
    # never reads a half-written file
    tmp = STATUS_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(status, f)
    os.replace(tmp, STATUS_FILE)


def main():
    signal.signal(signal.SIGTERM, stop)
    os.makedirs(DATA_DIR, exist_ok=True)

    battery = load_battery()
    mode = "Auto"
    print(f"{ROBOT_NAME}: booting with battery at {battery:.0f}%")

    while True:
        if mode == "Charging":
            battery = min(100.0, battery + 2.0)
            speed = 0.0
            if battery >= 100.0:
                mode = "Auto"
        else:
            battery = max(0.0, battery - 0.5)
            speed = round(random.uniform(0.2, 0.8), 2)
            if battery <= 15.0:
                mode = "Charging"

        status = {
            "robot_name": ROBOT_NAME,
            "battery": round(battery, 1),
            "speed": speed,
            "mode": mode,
            "timestamp": datetime.now().strftime("%H:%M:%S"),
        }
        write_status(status)
        print(f"{status['timestamp']}  battery={battery:5.1f}%  speed={speed:.2f} m/s  mode={mode}")
        time.sleep(1)


if __name__ == "__main__":
    main()
