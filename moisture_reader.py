"""
moisture_reader.py — World War Tree
Connects to PlantBoi ESP8266 WiFi sensor and reads moisture data.
"""

import urllib.request
import json
import time
import threading

PLANTBOI_URL = "http://192.168.4.1/moisture"
READ_INTERVAL = 3


class MoistureReader:
    def __init__(self):
        self.moisture = 25       # default to 25% when no sensor (normal damage)
        self.connected = False
        self._running = False
        self._thread = None

    def start(self):
        self._running = True
        self._thread = threading.Thread(target=self._read_loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False

    def _read_loop(self):
        while self._running:
            try:
                req = urllib.request.Request(PLANTBOI_URL, method="GET")
                with urllib.request.urlopen(req, timeout=3) as resp:
                    data = json.loads(resp.read().decode())
                    if "moisture" in data:
                        self.moisture = max(0, min(100, int(data["moisture"])))
                    elif "value" in data:
                        self.moisture = max(0, min(100, int(data["value"])))
                    self.connected = True
            except Exception:
                self.connected = False
            time.sleep(READ_INTERVAL)

    def damage_multiplier(self):
        """70%+ = 2x, 40-69% = 1.5x, 20-39% = 1x, under 20% = 0.5x"""
        if self.moisture >= 70:
            return 2.0
        elif self.moisture >= 40:
            return 1.5
        elif self.moisture >= 20:
            return 1.0
        else:
            return 0.5

    def sword_powered(self):
        """Is the sword glowing blue? True at 70%+"""
        return self.moisture >= 70

    def shield_recharge_multiplier(self):
        return 1.0 + (self.moisture / 200.0)

    def power_level(self):
        if self.moisture >= 70:
            return "SUPERCHARGED"
        elif self.moisture >= 40:
            return "Powered Up"
        elif self.moisture >= 20:
            return "Normal"
        else:
            return "Weak"

    def status_text(self):
        if not self.connected:
            return "No sensor"
        return f"{self.moisture}% {self.power_level()}"

    def bar_color(self):
        if not self.connected:
            return (100, 100, 100)
        r = int(255 * (1 - self.moisture / 100))
        g = int(255 * (self.moisture / 100))
        return (r, g, 50)


if __name__ == "__main__":
    print("Testing PlantBoi connection...")
    reader = MoistureReader()
    reader.start()
    try:
        for i in range(10):
            time.sleep(3)
            print(f"  {reader.status_text()} | dmg={reader.damage_multiplier():.1f}x | glow={reader.sword_powered()}")
    except KeyboardInterrupt:
        pass
    reader.stop()
