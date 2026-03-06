"""Alert management routes."""
import logging
from typing import List

from fastapi import APIRouter, HTTPException
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from api.models import AlertAckRequest, AlertResponse
from cache import get_cache
from database import async_session

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/alerts", response_model=List[AlertResponse])
async def get_alerts(limit: int = 50, offset: int = 0) -> List[AlertResponse]:
    """Get recent alerts with pagination."""
    cache_key = f"alerts:{limit}:{offset}"
    cache_client = get_cache()

    # Try to get from cache first
    cached_alerts = cache_client.get(cache_key)
    if cached_alerts:
        logger.info("Returning alerts from cache")
        return [AlertResponse(**alert) for alert in cached_alerts]

    try:
        async with async_session() as session:
            stmt = text(
                """
                SELECT a.id, a.timestamp, a.boat_id, b.name as boat_name, a.severity, a.hazard_prob, a.message, a.mqtt_published
                FROM alerts a
                LEFT JOIN boats b ON a.boat_id = b.boat_id
                ORDER BY a.timestamp DESC
                LIMIT :limit OFFSET :offset;
                """
            )

            result = await session.execute(
                stmt, {"limit": limit, "offset": offset}
            )
            alerts = [
                AlertResponse(
                    id=row[0],
                    timestamp=row[1],
                    boat_id=row[2],
                    boat_name=row[3],
                    severity=row[4],
                    hazard_prob=float(row[5]),
                    message=row[6],
                    mqtt_published=row[7],
                )
                for row in result.fetchall()
            ]

            # Cache the result
            cache_client.set(cache_key, [alert.dict() for alert in alerts])
            logger.info("Cached alerts data")

            return alerts

    except Exception as e:
        logger.error(f"Error fetching alerts: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/acknowledge")
async def acknowledge_alert(request: AlertAckRequest) -> dict:
    """Acknowledge an alert."""
    try:
        async with async_session() as session:
            stmt = text(
                """
                INSERT INTO acks (alert_id, ack_type, notes)
                VALUES (:alert_id, :ack_type, :notes)
                RETURNING id;
                """
            )

            result = await session.execute(
                stmt,
                {
                    "alert_id": request.alert_id,
                    "ack_type": request.ack_type,
                    "notes": request.notes,
                },
            )

            ack_id = result.scalar()
            await session.commit()

            logger.info(f"Alert {request.alert_id} acknowledged")
            return {"ack_id": ack_id, "alert_id": request.alert_id}

    except Exception as e:
        logger.error(f"Error acknowledging alert: {e}")
        raise HTTPException(status_code=500, detail=str(e))
