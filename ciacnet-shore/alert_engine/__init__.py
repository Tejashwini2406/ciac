"""Alert engine for generating and managing alerts."""
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional, Tuple

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from config import get_settings
from mqtt_client import get_mqtt_client

logger = logging.getLogger(__name__)

settings = get_settings()


class AlertEngine:
    """Generate alerts based on model predictions."""

    def __init__(
        self,
        critical_threshold: float = settings.alert_critical_threshold,
        warning_threshold: float = settings.alert_warning_threshold,
    ):
        """Initialize alert engine.

        Args:
            critical_threshold: Probability threshold for critical alert
            warning_threshold: Probability threshold for warning alert
        """
        self.critical_threshold = critical_threshold
        self.warning_threshold = warning_threshold

    def classify_hazard(self, hazard_prob: float) -> Tuple[str, str]:
        """Classify hazard level based on probability.

        Args:
            hazard_prob: Hazard probability (0-1)

        Returns:
            Tuple of (severity_level, description)
        """
        if hazard_prob >= self.critical_threshold:
            return "critical", "CRITICAL HAZARD - Seek safe harbor immediately"
        elif hazard_prob >= self.warning_threshold:
            return "warning", "WARNING - Severe weather approaching"
        else:
            return "safe", "Safe conditions"

    async def create_alert(
        self,
        boat_id: str,
        lat: float,
        lon: float,
        hazard_prob: float,
        model_explanation: List[Dict],
        session: AsyncSession,
    ) -> Optional[int]:
        """Create alert in database.

        Args:
            boat_id: Boat identifier
            lat: Latitude
            lon: Longitude
            hazard_prob: Hazard probability
            model_explanation: Model explanation features
            session: Database session

        Returns:
            Alert ID if successful
        """
        severity, message = self.classify_hazard(hazard_prob)

        # Build full message with explanation
        explanation_str = ", ".join(
            [f"{feat['feature']}: {feat['impact']:.2f}" for feat in model_explanation]
        )
        full_message = f"{message} - Top features: {explanation_str}"

        try:
            # Insert alert
            stmt = text(
                """
                INSERT INTO alerts (timestamp, boat_id, severity, hazard_prob, location, message)
                VALUES (:timestamp, :boat_id, :severity, :hazard_prob, 
                        ST_Point(:lon, :lat, 4326), :message)
                RETURNING id;
                """
            )

            result = await session.execute(
                stmt,
                {
                    "timestamp": datetime.utcnow(),
                    "boat_id": boat_id,
                    "severity": severity,
                    "hazard_prob": hazard_prob,
                    "lat": lat,
                    "lon": lon,
                    "message": full_message,
                },
            )

            alert_id = result.scalar()
            await session.commit()
            logger.info(
                f"Alert created: id={alert_id}, boat={boat_id}, "
                f"severity={severity}, prob={hazard_prob:.2f}"
            )
            return alert_id

        except Exception as e:
            logger.error(f"Error creating alert: {e}")
            return None

    async def publish_alert(
        self, boat_id: str, alert_id: int, severity: str, message: str
    ) -> bool:
        """Publish alert via MQTT.

        Args:
            boat_id: Boat identifier
            alert_id: Alert database ID
            severity: Severity level
            message: Alert message

        Returns:
            True if published successfully
        """
        try:
            mqtt_client = get_mqtt_client()

            alert_payload = {
                "alert_id": alert_id,
                "boat_id": boat_id,
                "timestamp": datetime.utcnow().isoformat(),
                "severity": severity,
                "message": message,
            }

            success = mqtt_client.publish_alert(boat_id, alert_payload)

            if success:
                # Update flag in database
                try:
                    # Note: This is async, would need session
                    logger.info(f"Alert {alert_id} published to MQTT")
                except Exception as e:
                    logger.warning(f"Could not update MQTT flag: {e}")

            return success

        except Exception as e:
            logger.error(f"Error publishing alert: {e}")
            return False

    async def get_boats_in_region(
        self, lat: float, lon: float, radius_km: float, session: AsyncSession
    ) -> List[Dict]:
        """Get boats within radius of location.

        Args:
            lat: Center latitude
            lon: Center longitude
            radius_km: Search radius in kilometers
            session: Database session

        Returns:
            List of boat dictionaries
        """
        try:
            stmt = text(
                """
                SELECT boat_id, name, ST_Distance(
                    ST_Point(:lon, :lat, 4326)::geography,
                    last_location::geography
                ) as distance_m
                FROM boats
                WHERE active = TRUE
                AND ST_DWithin(
                    last_location::geography,
                    ST_Point(:lon, :lat, 4326)::geography,
                    :radius_m
                )
                ORDER BY distance_m
                LIMIT 20;
                """
            )

            result = await session.execute(
                stmt,
                {
                    "lat": lat,
                    "lon": lon,
                    "radius_m": radius_km * 1000,
                },
            )

            boats = [dict(row) for row in result.mappings()]
            return boats

        except Exception as e:
            logger.error(f"Error querying boats: {e}")
            return []


def get_alert_engine() -> AlertEngine:
    """Get alert engine instance."""
    return AlertEngine(
        critical_threshold=settings.alert_critical_threshold,
        warning_threshold=settings.alert_warning_threshold,
    )
