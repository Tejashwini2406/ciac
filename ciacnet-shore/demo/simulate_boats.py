"""Demo simulation of boats receiving alerts."""
import asyncio
import json
import logging
from datetime import datetime

import paho.mqtt.client as mqtt

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def on_message(client, userdata, msg):
    """Callback when message is received."""
    payload = json.loads(msg.payload.decode())
    logger.info(f"Alert received on {msg.topic}: {json.dumps(payload, indent=2)}")


def run_mqtt_listener():
    """Listen for alerts on MQTT."""
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
    client.on_message = on_message

    logger.info("Connecting to MQTT broker...")
    try:
        client.connect("localhost", 1883, keepalive=60)
        client.subscribe("/ciac/mumbai/alerts/+")
        client.loop_start()

        logger.info("Listening for alerts. Press Ctrl+C to stop...")
        try:
            while True:
                asyncio.sleep(1)
        except KeyboardInterrupt:
            logger.info("Stopping listener...")
            client.loop_stop()
            client.disconnect()
    except Exception as e:
        logger.error(f"MQTT connection failed: {e}")


async def simulate_predictions():
    """Simulate making predictions via API."""
    import httpx

    # Sample boat locations near Mumbai
    boats = [
        {"id": "demo_boat_1", "lat": 18.9520, "lon": 72.8296},
        {"id": "demo_boat_2", "lat": 19.0176, "lon": 72.8479},
        {"id": "demo_boat_3", "lat": 19.0500, "lon": 72.8800},
    ]

    # Weather scenarios
    scenarios = [
        {
            "name": "Safe conditions",
            "wind_speed": 8.5,
            "gust": 12.3,
            "mslp": 1015.2,
            "wave_hs": 0.8,
            "wave_tp": 5.5,
        },
        {
            "name": "Severe weather",
            "wind_speed": 22.5,
            "gust": 35.8,
            "mslp": 998.5,
            "wave_hs": 3.8,
            "wave_tp": 8.5,
        },
        {
            "name": "Warning conditions",
            "wind_speed": 18.2,
            "gust": 26.5,
            "mslp": 1002.3,
            "wave_hs": 2.5,
            "wave_tp": 7.2,
        },
    ]

    try:
        async with httpx.AsyncClient() as client:
            for scenario in scenarios:
                logger.info(f"\n=== {scenario['name']} ===")

                for boat in boats:
                    payload = {
                        "timestamp": datetime.utcnow().isoformat(),
                        "lat": boat["lat"],
                        "lon": boat["lon"],
                        **{k: v for k, v in scenario.items() if k != "name"},
                    }

                    try:
                        response = await client.post(
                            "http://localhost:8000/predict",
                            json=payload,
                            timeout=10.0,
                        )

                        if response.status_code == 200:
                            result = response.json()
                            logger.info(
                                f"{boat['id']}: {result['label']} "
                                f"(prob={result['hazard_prob']:.2f})"
                            )
                        else:
                            logger.error(
                                f"Prediction failed for {boat['id']}: "
                                f"{response.status_code}"
                            )

                    except Exception as e:
                        logger.error(f"Error predicting for {boat['id']}: {e}")

                    await asyncio.sleep(0.5)

                await asyncio.sleep(2)

    except Exception as e:
        logger.error(f"Demo simulation failed: {e}")


async def main():
    """Run demo simulation."""
    logger.info("Starting CIAC-Net demo simulation...")
    logger.info("Make sure docker-compose is running: docker-compose up")

    # Start MQTT listener in background
    import threading

    mqtt_thread = threading.Thread(target=run_mqtt_listener, daemon=True)
    mqtt_thread.start()

    await asyncio.sleep(2)

    # Run predictions
    await simulate_predictions()


if __name__ == "__main__":
    asyncio.run(main())
