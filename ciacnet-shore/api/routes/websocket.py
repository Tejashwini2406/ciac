"""WebSocket routes for real-time updates."""
import logging
from typing import Dict, List

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

logger = logging.getLogger(__name__)
router = APIRouter()

# Store active WebSocket connections
active_connections: Dict[str, List[WebSocket]] = {
    "boats": [],
    "alerts": [],
}


async def broadcast_update(channel: str, data: dict):
    """Broadcast update to all connected clients on a channel."""
    disconnected = []
    for connection in active_connections.get(channel, []):
        try:
            await connection.send_json(data)
        except Exception as e:
            logger.error(f"Failed to send to connection: {e}")
            disconnected.append(connection)

    # Remove disconnected connections
    for conn in disconnected:
        if conn in active_connections[channel]:
            active_connections[channel].remove(conn)


@router.websocket("/ws/boats")
async def websocket_boats(websocket: WebSocket):
    """WebSocket endpoint for boat updates."""
    await websocket.accept()
    active_connections["boats"].append(websocket)

    try:
        while True:
            # Keep connection alive, updates are sent via broadcast_update
            data = await websocket.receive_text()
            # Echo back for keep-alive
            await websocket.send_text(data)
    except WebSocketDisconnect:
        if websocket in active_connections["boats"]:
            active_connections["boats"].remove(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        if websocket in active_connections["boats"]:
            active_connections["boats"].remove(websocket)


@router.websocket("/ws/alerts")
async def websocket_alerts(websocket: WebSocket):
    """WebSocket endpoint for alert updates."""
    await websocket.accept()
    active_connections["alerts"].append(websocket)

    try:
        while True:
            # Keep connection alive, updates are sent via broadcast_update
            data = await websocket.receive_text()
            # Echo back for keep-alive
            await websocket.send_text(data)
    except WebSocketDisconnect:
        if websocket in active_connections["alerts"]:
            active_connections["alerts"].remove(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        if websocket in active_connections["alerts"]:
            active_connections["alerts"].remove(websocket)
