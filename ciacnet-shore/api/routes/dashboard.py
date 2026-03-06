"""WebSocket endpoint and static dashboard routes."""
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard_index():
    """Serve the simple dashboard HTML."""
    html_path = "api/static/dashboard.html"
    try:
        with open(html_path, "r") as f:
            return HTMLResponse(content=f.read(), status_code=200)
    except Exception as e:
        logger.error(f"Failed to read dashboard HTML: {e}")
        return HTMLResponse(content="<h1>Dashboard not available</h1>", status_code=500)


class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        try:
            self.active_connections.remove(websocket)
        except ValueError:
            pass

    async def broadcast(self, message: str):
        for connection in list(self.active_connections):
            try:
                await connection.send_text(message)
            except Exception:
                logger.exception("Failed to send message to websocket")


manager = ConnectionManager()


@router.websocket("/ws/boats")
async def websocket_boats(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # keep connection alive; receive is optional
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
