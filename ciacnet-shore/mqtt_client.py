"""MQTT client for publishing alerts."""
import asyncio
import json
import logging
from typing import Optional

import paho.mqtt.client as mqtt

from config import get_settings

logger = logging.getLogger(__name__)

settings = get_settings()


class MQTTClient:
    """MQTT client for publishing alerts."""

    def __init__(
        self,
        broker: str = settings.mqtt_broker,
        port: int = settings.mqtt_port,
        username: Optional[str] = settings.mqtt_username,
        password: Optional[str] = settings.mqtt_password,
        tls_enabled: bool = settings.mqtt_tls_enabled,
    ):
        """Initialize MQTT client.

        Args:
            broker: MQTT broker hostname/IP
            port: MQTT broker port
            username: MQTT username (optional)
            password: MQTT password (optional)
            tls_enabled: Enable TLS encryption
        """
        self.broker = broker
        self.port = port
        self.username = username
        self.password = password
        self.tls_enabled = tls_enabled
        self.client = None
        self.connected = False

    def connect(self):
        """Connect to MQTT broker."""
        try:
            self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
            self.client.on_connect = self._on_connect
            self.client.on_disconnect = self._on_disconnect
            self.client.on_publish = self._on_publish

            if self.username and self.password:
                self.client.username_pw_set(self.username, self.password)

            if self.tls_enabled:
                self.client.tls_set()

            self.client.connect(self.broker, self.port, keepalive=60)
            self.client.loop_start()
            self.connected = True
            logger.info(f"Connected to MQTT broker at {self.broker}:{self.port}")
        except Exception as e:
            logger.error(f"Failed to connect to MQTT broker: {e}")
            self.connected = False

    def disconnect(self):
        """Disconnect from MQTT broker."""
        if self.client:
            self.client.loop_stop()
            self.client.disconnect()
            self.connected = False
            logger.info("Disconnected from MQTT broker")

    def publish(self, topic: str, payload: dict, qos: int = 1) -> bool:
        """Publish message to topic.

        Args:
            topic: MQTT topic
            payload: Message payload (dict)
            qos: Quality of Service (0, 1, or 2)

        Returns:
            True if successful, False otherwise
        """
        if not self.connected or not self.client:
            logger.warning("MQTT client not connected, cannot publish")
            return False

        try:
            message = json.dumps(payload)
            result = self.client.publish(topic, message, qos=qos)
            if result.rc == mqtt.MQTT_ERR_SUCCESS:
                logger.info(f"Published to {topic}: {message}")
                return True
            else:
                logger.error(f"Failed to publish to {topic}: {result.rc}")
                return False
        except Exception as e:
            logger.error(f"Error publishing to {topic}: {e}")
            return False

    def publish_alert(self, boat_id: str, alert: dict) -> bool:
        """Publish alert for a boat.

        Args:
            boat_id: Boat identifier
            alert: Alert dictionary

        Returns:
            True if successful
        """
        topic = f"{settings.mqtt_topic_prefix}/alerts/{boat_id}"
        return self.publish(topic, alert)

    def _on_connect(self, client, userdata, flags, rc):
        """Callback when client connects."""
        if rc == 0:
            logger.info("MQTT client connected")
        else:
            logger.error(f"MQTT connection failed with code {rc}")

    def _on_disconnect(self, client, userdata, rc):
        """Callback when client disconnects."""
        if rc != 0:
            logger.warning(f"Unexpected disconnection: {rc}")

    def _on_publish(self, client, userdata, mid):
        """Callback when message is published."""
        pass


# Global MQTT client instance
_mqtt_client: Optional[MQTTClient] = None


def get_mqtt_client() -> MQTTClient:
    """Get or create MQTT client."""
    global _mqtt_client
    if _mqtt_client is None:
        _mqtt_client = MQTTClient()
        _mqtt_client.connect()
    return _mqtt_client


def close_mqtt_client():
    """Close MQTT client."""
    global _mqtt_client
    if _mqtt_client:
        _mqtt_client.disconnect()
        _mqtt_client = None
