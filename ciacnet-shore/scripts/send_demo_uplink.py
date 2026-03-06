"""Send demo uplinks to the Shore API demo endpoint.

Usage:
  PYTHONPATH=. python3 scripts/send_demo_uplink.py
"""
import json
import time
from datetime import datetime

import httpx


def make_payload(boat_id: str, lat: float, lon: float, wind_speed: float = 10.0):
    return {
        "device_id": boat_id,
        "timestamp": datetime.utcnow().isoformat(),
        "gps_lat": lat,
        "gps_lon": lon,
        "battery_level": 87,
        "hazard_flag": False,
        "message_code": "OK",
        "wind_speed": wind_speed,
    }


def main():
    url = "http://localhost:8000/demo/uplink"
    boats = [
        ("demo_boat_1", 18.95, 72.83),
        ("demo_boat_2", 19.02, 72.85),
        ("demo_boat_3", 19.05, 72.88),
    ]

    with httpx.Client(timeout=5.0) as client:
        for boat in boats:
            payload = make_payload(boat[0], boat[1], boat[2], wind_speed=12.0)
            try:
                r = client.post(url, json=payload)
                print(f"Sent uplink for {boat[0]} -> status {r.status_code} body={r.text}")
            except Exception as e:
                print(f"Failed to send uplink for {boat[0]}: {e}")
            time.sleep(1)


if __name__ == "__main__":
    main()
