"""Demo endpoints to inject uplinks for testing without LoRa hardware."""
import json
import logging
from datetime import datetime

from fastapi import APIRouter, HTTPException, Depends

from api.models import PredictRequest
from mqtt_client import get_mqtt_client
from api.auth import require_api_key
from api.jwt_auth import require_auth

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/demo/uplink")
async def demo_uplink(payload: dict, _=Depends(require_api_key), auth=Depends(require_auth)) -> dict:
    """Accept a JSON payload and publish it to the MQTT uplink topic and the internal queue.

    Use this to simulate boat uplinks without LoRa hardware.
    Requires a valid API key (x-api-key header, optional in DEMO_MODE).
    """
    try:
        # enrich payload
        payload.setdefault("timestamp", datetime.utcnow().isoformat())

        # publish to MQTT topic used by listener
        client = get_mqtt_client()
        topic = "/ciac/mumbai/uplink/demo"
        success = client.publish(topic, payload)

        return {"published": success}
    except Exception as e:
        logger.exception("Demo uplink failed")
        raise HTTPException(status_code=500, detail=str(e))
