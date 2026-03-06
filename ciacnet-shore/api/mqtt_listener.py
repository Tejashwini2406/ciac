"""Background MQTT listener for uplink messages."""
import asyncio
import json
import logging
import threading
from typing import Optional

import paho.mqtt.client as mqtt

from config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class MQTTListener:
    def __init__(self, app):
        self.app = app
        self.client: Optional[mqtt.Client] = None
        self.thread: Optional[threading.Thread] = None
        self.running = False

    def _on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            logger.info("MQTT listener connected")
            topic = f"{settings.mqtt_topic_prefix}/uplink/#"
            client.subscribe(topic)
            logger.info(f"Subscribed to topic {topic}")
        else:
            logger.error(f"MQTT connect failed with rc={rc}")

    def _on_message(self, client, userdata, msg):
        try:
            payload = json.loads(msg.payload.decode())
        except Exception as e:
            logger.warning(f"Failed to decode MQTT payload: {e}")
            return

        # Put the message into an asyncio queue for processing and persist
        try:
            queue: asyncio.Queue = self.app.state.uplink_queue

            # enqueue for existing processors
            if hasattr(self, "loop") and self.loop is not None:
                self.loop.call_soon_threadsafe(queue.put_nowait, {"topic": msg.topic, "payload": payload})
            else:
                # fallback: try to put in queue synchronously
                try:
                    queue.put_nowait({"topic": msg.topic, "payload": payload})
                except Exception:
                    logger.debug("Failed to put uplink into queue synchronously")

            # also persist to database asynchronously if we have a loop
            if hasattr(self, "loop") and self.loop is not None:
                from asyncio import run_coroutine_threadsafe

                run_coroutine_threadsafe(self._store_uplink(msg.topic, payload), self.loop)
            else:
                logger.debug("No running loop; skipping DB persist of uplink")
        except Exception as e:
            logger.error(f"Failed to enqueue uplink message: {e}")

    def start(self):
        if self.running:
            return

        # capture the running asyncio loop so we can schedule coroutines from
        # the MQTT background thread
        try:
            self.loop = asyncio.get_running_loop()
        except RuntimeError:
            self.loop = None

        self.client = mqtt.Client()
        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message

        if settings.mqtt_username and settings.mqtt_password:
            self.client.username_pw_set(settings.mqtt_username, settings.mqtt_password)

        if settings.mqtt_tls_enabled:
            self.client.tls_set()

        # Connect and start loop in a background thread
        try:
            self.client.connect(settings.mqtt_broker, settings.mqtt_port, keepalive=60)
        except Exception as e:
            logger.error(f"Failed to connect MQTT listener: {e}")
            return

        self.running = True

        def _run():
            try:
                self.client.loop_forever()
            except Exception as e:
                logger.error(f"MQTT listener loop error: {e}")

        self.thread = threading.Thread(target=_run, daemon=True)
        self.thread.start()

    async def _store_uplink(self, topic: str, payload: dict):
        """Persist uplink message to the database."""
        try:
            import json

            from api.db_models import Uplink
            from database import get_session

            async with get_session() as session:
                upl = Uplink(topic=topic, payload=json.dumps(payload))
                session.add(upl)
                # commit happens in context manager
        except Exception as e:
            logger.exception(f"Failed to store uplink to DB: {e}")

    def stop(self):
        if not self.running:
            return
        try:
            if self.client:
                self.client.disconnect()
        except Exception:
            pass
        self.running = False


def start_mqtt_listener(app):
    """Attach an uplink queue and start the MQTT listener."""
    if not hasattr(app.state, "uplink_queue"):
        app.state.uplink_queue = asyncio.Queue()

    listener = MQTTListener(app)
    app.state.mqtt_listener = listener
    listener.start()
    logger.info("MQTT listener started")

    # Also forward uplinks to connected dashboard websockets if present
    from api.routes.dashboard import manager as ws_manager

    async def _forward_to_dashboard():
        q = app.state.uplink_queue
        while True:
            item = await q.get()
            try:
                # broadcast JSON string
                import json

                msg = json.dumps({"topic": item.get("topic"), "payload": item.get("payload")})
                await ws_manager.broadcast(msg)
            except Exception:
                logger.exception("Failed to broadcast uplink to dashboard")

    try:
        loop = asyncio.get_running_loop()
        app.state._dashboard_forwarder = loop.create_task(_forward_to_dashboard())
    except RuntimeError:
        logger.info("Async loop not running; dashboard forwarder not started")


def stop_mqtt_listener(app):
    if hasattr(app.state, "mqtt_listener"):
        try:
            app.state.mqtt_listener.stop()
        except Exception:
            pass
        logger.info("MQTT listener stopped")
