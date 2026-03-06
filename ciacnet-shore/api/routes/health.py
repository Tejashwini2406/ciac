"""Health check routes."""
import logging

from fastapi import APIRouter

from api.models import HealthResponse
from mqtt_client import get_mqtt_client

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Health check endpoint."""
    try:
        mqtt_client = get_mqtt_client()
        mqtt_status = "healthy" if mqtt_client.connected else "disconnected"
    except Exception as e:
        logger.warning(f"MQTT health check failed: {e}")
        mqtt_status = "error"

    return HealthResponse(
        status="healthy",
        database="connected",
        mqtt=mqtt_status,
        model="loaded",
    )
