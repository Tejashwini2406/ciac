"""Unit tests for feature engineering."""
import pytest
from datetime import datetime, timedelta

from features.feature_engineering import FeatureEngineer


@pytest.fixture
def engineer():
    """Create feature engineer."""
    return FeatureEngineer(window_minutes=30)


@pytest.fixture
def sample_readings():
    """Create sample readings."""
    base_time = datetime(2025, 11, 14, 12, 0, 0)
    return [
        {
            "timestamp": base_time - timedelta(minutes=30),
            "lat": 18.95,
            "lon": 72.83,
            "source": "test",
            "wind_speed": 10.0,
            "gust": 15.0,
            "mslp": 1010.0,
            "wave_hs": 1.5,
            "wave_tp": 6.0,
        },
        {
            "timestamp": base_time,
            "lat": 18.95,
            "lon": 72.83,
            "source": "test",
            "wind_speed": 12.0,
            "gust": 18.0,
            "mslp": 1008.0,
            "wave_hs": 1.8,
            "wave_tp": 6.2,
        },
    ]


def test_compute_gust_ratio(engineer, sample_readings):
    """Test gust ratio computation."""
    features = engineer.compute_features(sample_readings)

    assert len(features) == 2
    assert features[1]["gust_ratio"] is not None
    assert features[1]["gust_ratio"] > 1.0


def test_pressure_drop(engineer, sample_readings):
    """Test pressure drop computation."""
    features = engineer.compute_features(sample_readings)

    assert len(features) == 2
    assert features[1]["pressure_drop_30m"] is not None
    # Pressure dropped from 1010.0 to 1008.0, so drop is 2.0
    assert features[1]["pressure_drop_30m"] == 2.0


def test_wave_steepness(engineer, sample_readings):
    """Test wave steepness computation."""
    features = engineer.compute_features(sample_readings)

    assert features[0]["wave_steepness"] is not None
    assert features[0]["wave_steepness"] > 0


def test_empty_readings(engineer):
    """Test with empty readings."""
    features = engineer.compute_features([])
    assert features == []
