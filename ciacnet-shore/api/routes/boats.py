"""Boat management routes."""
import logging
from typing import List

from fastapi import APIRouter, HTTPException
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from api.models import BoatResponse
from cache import get_cache
from database import async_session

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/boats", response_model=List[BoatResponse])
async def get_boats() -> List[BoatResponse]:
    """Get all boats."""
    cache_key = "boats:all"
    cache_client = get_cache()

    # Try to get from cache first
    cached_boats = cache_client.get(cache_key)
    if cached_boats:
        logger.info("Returning boats from cache")
        return [BoatResponse(**boat) for boat in cached_boats]

    try:
        async with async_session() as session:
            # Get boats with their recent alerts
            stmt = text(
                """
                SELECT
                    b.id, b.boat_id, b.name, b.mmsi, b.lat, b.lon, b.speed_kn, b.status,
                    b.last_location, b.last_update, b.preferred_comm, b.phone_number, b.email, b.active,
                    COALESCE(json_agg(
                        json_build_object(
                            'id', a.id,
                            'boat_id', a.boat_id,
                            'severity', a.severity,
                            'message', a.message,
                            'time', a.timestamp
                        ) ORDER BY a.timestamp DESC
                    ) FILTER (WHERE a.id IS NOT NULL), '[]') as alerts
                FROM boats b
                LEFT JOIN alerts a ON b.boat_id = a.boat_id
                    AND a.timestamp >= NOW() - INTERVAL '24 hours'
                    AND a.severity IN ('critical', 'high')
                GROUP BY b.id, b.boat_id, b.name, b.mmsi, b.lat, b.lon, b.speed_kn, b.status,
                         b.last_location, b.last_update, b.preferred_comm, b.phone_number, b.email, b.active
                ORDER BY b.name;
                """
            )

            result = await session.execute(stmt)
            boats = []
            for row in result.fetchall():
                boat_data = {
                    'id': row[0],
                    'boat_id': row[1],
                    'name': row[2],
                    'mmsi': row[3],
                    'lat': row[4],
                    'lon': row[5],
                    'speed_kn': row[6],
                    'status': row[7],
                    'last_seen': row[8] or row[9],  # Use last_update if last_seen not available
                    'alerts': row[14] if len(row) > 14 and row[14] else [],
                    'last_location': row[10],
                    'last_update': row[9],
                    'preferred_comm': row[11],
                    'phone_number': row[12],
                    'email': str(row[12]) if row[12] is not None else None,
                    'active': row[15] if len(row) > 15 else True
                }
                boats.append(BoatResponse(**boat_data))

            # Cache the result
            cache_client.set(cache_key, [boat.dict() for boat in boats])
            logger.info("Cached boats data")

            return boats

    except Exception as e:
        logger.error(f"Error fetching boats: {e}")
        raise HTTPException(status_code=500, detail=str(e))
