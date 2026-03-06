"""Pydantic models for API requests/responses."""
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class PredictRequest(BaseModel):
    """Request for prediction endpoint."""

    timestamp: datetime = Field(default_factory=datetime.utcnow)
    lat: float = Field(..., ge=-90, le=90)
    lon: float = Field(..., ge=-180, le=180)
    wind_speed: Optional[float] = None
    gust: Optional[float] = None
    mslp: Optional[float] = None
    wave_hs: Optional[float] = None
    wave_tp: Optional[float] = None
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    pressure_drop_30m: Optional[float] = None
    gust_ratio: Optional[float] = None
    wave_steepness: Optional[float] = None
    rolling_mean_wind_3h: Optional[float] = None
    rolling_mean_mslp_3h: Optional[float] = None


class FeatureImportance(BaseModel):
    """Feature importance for model explanation."""

    feature: str
    impact: float


class PredictResponse(BaseModel):
    """Response from prediction endpoint."""

    hazard_prob: float = Field(..., ge=0, le=1)
    label: str = Field(..., description="safe, warning, or critical")
    explanation: List[FeatureImportance]
    timestamp: datetime


class AlertResponse(BaseModel):
    """Alert response model."""

    id: int
    timestamp: datetime
    boat_id: str
    boat_name: Optional[str]
    severity: str
    hazard_prob: float
    message: str
    mqtt_published: bool


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    database: str
    mqtt: str
    model: str


class AlertAckRequest(BaseModel):
    """Request to acknowledge an alert."""

    alert_id: int
    notes: Optional[str] = None
    ack_type: str = Field(default="manual", description="manual or auto")


class BoatResponse(BaseModel):
    """Boat response model."""

    id: int
    boat_id: str
    name: Optional[str]
    mmsi: Optional[str]
    lat: Optional[float]
    lon: Optional[float]
    speed_kn: Optional[float]
    status: Optional[str]
    last_seen: Optional[datetime]
    alerts: Optional[List[dict]] = []
    last_location: Optional[str]
    last_update: Optional[datetime]
    preferred_comm: Optional[str]
    phone_number: Optional[str]
    email: Optional[str]
    active: bool


class LoginRequest(BaseModel):
    """Login request model."""

    username: str
    password: str


class LoginResponse(BaseModel):
    """Login response model."""

    token: str
    user: dict


class UserResponse(BaseModel):
    """User response model."""

    username: str
    role: Optional[str] = "user"
