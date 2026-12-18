"""Monitor: polls the dashboard over the compose network and warns about low battery."""

import json
import time
import urllib.request

# "dashboard" is the SERVICE NAME from compose.yaml, resolved by Docker's DNS.
# Port 8000 is the port inside the container, not the published one.
URL = "http://dashboard:8000/data/status.json"
LOW_BATTERY = 20.0

print(f"monitor: watching {URL}")

while True:
    try:
        with urllib.request.urlopen(URL, timeout=2) as response:
            status = json.load(response)
        line = f"{status['robot_name']}: battery {status['battery']:5.1f}%  mode {status['mode']}"
        if status["battery"] < LOW_BATTERY:
            line += "  <-- LOW BATTERY!"
        print(line)
    except Exception as error:  # e.g. robot hasn't written anything yet
        print(f"monitor: no data yet ({error})")
    time.sleep(3)
