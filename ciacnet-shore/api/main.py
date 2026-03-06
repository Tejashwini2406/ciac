"""FastAPI main application."""
import logging
import logging.config

import structlog
import asyncio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import Counter, Histogram

from api.routes import alerts, health, predict, websocket
from api.routes import dashboard
from config import get_settings
from database import close_db, init_db

# Configure logging
logging.config.dictConfig(
    {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "default": {
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
            },
            "json": {
                "()": structlog.processors.JSONRenderer,
            },
        },
        "handlers": {
            "default": {
                "level": "INFO",
                "class": "logging.StreamHandler",
                "formatter": "default",
            },
        },
        "root": {
            "level": "INFO",
            "handlers": ["default"],
        },
    }
)

logger = logging.getLogger(__name__)

settings = get_settings()

# Create FastAPI app
app = FastAPI(
    title="CIAC-Net Shore",
    description="Shore-side software for CIAC-Net (Mumbai Port)",
    version="0.1.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Prometheus metrics
request_count = Counter(
    "http_requests_total", "Total HTTP requests", ["method", "endpoint"]
)
request_duration = Histogram(
    "http_request_duration_seconds", "HTTP request duration", ["method", "endpoint"]
)

# Add Prometheus metrics endpoint (commented out for MVP)
# metrics_app = make_wsgi_app()
# app.add_middleware(WSGIMiddleware, app=metrics_app)


# Include routers
app.include_router(health.router, tags=["Health"])
app.include_router(predict.router, tags=["Inference"])
app.include_router(alerts.router, tags=["Alerts"])
app.include_router(dashboard.router, tags=["Dashboard"])
app.include_router(websocket.router, tags=["WebSocket"])
from api.routes.auth import router as auth_router
app.include_router(auth_router, tags=["Auth"])
from api.routes.boats import router as boats_router
app.include_router(boats_router, tags=["Boats"])
from api.routes.demo import router as demo_router
app.include_router(demo_router, tags=["Demo"])


@app.on_event("startup")
async def startup_event():
    """Initialize on startup."""
    logger.info("Starting CIAC-Net Shore API")
    await init_db()
    from api.routes.predict import load_model
    from api.mqtt_listener import start_mqtt_listener

    # Load model and start MQTT listener + uplink processor
    load_model()
    start_mqtt_listener(app)

    # Start a background task to process uplinks from the listener
    async def _process_uplinks():
        import asyncio
        from logging import getLogger

        log = getLogger("uplink_processor")
        queue = app.state.uplink_queue
        while True:
            try:
                item = await queue.get()
                # For MVP, just log the uplink; further processing can store to DB
                log.info(
                    f"Uplink received: topic={item.get('topic')} payload={item.get('payload')}"
                )
            except asyncio.CancelledError:
                break
            except Exception as e:
                log.error(f"Error processing uplink: {e}")

    # Use asyncio.create_task on the running loop
    try:
        loop = asyncio.get_running_loop()
        app.state._uplink_task = loop.create_task(_process_uplinks())
    except RuntimeError:
        # Not running in asyncio loop (e.g., during some tests); skip task creation
        logger.info("Async loop not running; uplink processor task not started")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Shutting down CIAC-Net Shore API")
    await close_db()
    from mqtt_client import close_mqtt_client
    from api.mqtt_listener import stop_mqtt_listener

    # Stop mqtt components
    try:
        if hasattr(app.state, "_uplink_task"):
            app.state._uplink_task.cancel()
    except Exception:
        pass

    stop_mqtt_listener(app)
    close_mqtt_client()


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "CIAC-Net Shore",
        "version": "0.1.0",
        "docs": "/docs",
    }


@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint."""
    return {"status": "OK"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host=settings.api_host,
        port=settings.api_port,
        workers=settings.api_workers,
    )
