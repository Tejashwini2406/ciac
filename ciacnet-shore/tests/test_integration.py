"""Integration tests."""
import asyncio
import pytest

from data_fetchers import create_default_fetchers, FetcherManager


@pytest.mark.asyncio
async def test_end_to_end_pipeline():
    """Test end-to-end data pipeline."""
    # Create fetchers
    manager = create_default_fetchers(mock_mode=True)

    # Fetch data
    readings = await manager.fetch_all()

    # Verify we got readings
    assert len(readings) > 0

    # Check readings have required fields
    for reading in readings:
        assert reading.timestamp is not None
        assert reading.lat is not None
        assert reading.lon is not None
        assert reading.source is not None

    # Import feature engineering
    from features.feature_engineering import FeatureEngineer

    engineer = FeatureEngineer()

    # Compute features
    readings_dict = [
        {
            "timestamp": r.timestamp,
            "lat": r.lat,
            "lon": r.lon,
            "source": r.source,
            "wind_speed": r.wind_speed,
            "gust": r.gust,
            "mslp": r.mslp,
            "wave_hs": r.wave_hs,
            "wave_tp": r.wave_tp,
        }
        for r in readings
    ]

    features = engineer.compute_features(readings_dict)

    # Verify features
    assert len(features) > 0
    for feat in features:
        assert feat["timestamp"] is not None
        assert feat["lat"] is not None


@pytest.mark.asyncio
async def test_fetcher_manager():
    """Test fetcher manager."""
    manager = FetcherManager()

    # Initially empty
    assert len(manager.fetchers) == 0

    # Add fetchers
    from data_fetchers import OpenWeatherFetcher

    manager.add_fetcher(OpenWeatherFetcher())
    assert len(manager.fetchers) == 1

    # Fetch from all
    readings = await manager.fetch_all()
    assert len(readings) > 0
