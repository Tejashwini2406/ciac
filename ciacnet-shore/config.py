"""Configuration management for CIAC-Net Shore application."""
import os
from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    # Allow extra environment variables and read .env (Pydantic v2 style)
    model_config = {"extra": "ignore", "env_file": ".env", "case_sensitive": False}

    # PostgreSQL
    postgres_url: str = "postgresql://postgres:postgres@localhost:5432/ciac"
    postgres_echo: bool = False

    # MQTT
    mqtt_broker: str = "localhost"
    mqtt_port: int = 1883
    mqtt_username: Optional[str] = None
    mqtt_password: Optional[str] = None
    mqtt_tls_enabled: bool = False
    mqtt_topic_prefix: str = "/ciac/mumbai"

    # MinIO
    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin"
    minio_bucket: str = "ciac-data"
    minio_use_ssl: bool = False

    # Redis
    redis_url: str = "redis://localhost:6379"
    redis_cache_ttl: int = 3600  # 1 hour

    # JWT
    jwt_secret_key: str = "your-secret-key-here"
    jwt_algorithm: str = "HS256"
    jwt_expiration_hours: int = 24

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_workers: int = 4

    # OpenWeather
    owm_key: Optional[str] = None
    owm_mock_mode: bool = True

    # Model
    model_path: str = "/app/model_registry/model_v1.pkl"
    model_version: str = "v1"

    # Twilio (optional)
    twilio_sid: Optional[str] = None
    twilio_auth_token: Optional[str] = None
    twilio_from_number: Optional[str] = None

    # Feature Store
    feature_window_minutes: int = 30

    # Alert Thresholds
    alert_critical_threshold: float = 0.7
    alert_warning_threshold: float = 0.3

    # Logging
    log_level: str = "INFO"
    log_format: str = "json"

    # Feature flags
    enable_retraining: bool = False
    enable_sms_alerts: bool = False

    # Note: Pydantic v2 uses `model_config` instead of `Config`.


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


# Example usage for testing/defaults
if __name__ == "__main__":
    settings = get_settings()
    print(f"PostgreSQL URL: {settings.postgres_url}")
    print(f"MQTT Broker: {settings.mqtt_broker}:{settings.mqtt_port}")
