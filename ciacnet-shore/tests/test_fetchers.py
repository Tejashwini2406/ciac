"""Unit tests for data fetchers."""
import pytest
from datetime import datetime

from data_fetchers import INCOISFetcher, OpenWeatherFetcher, WeatherReading


@pytest.mark.asyncio
async def test_openweather_mock_fetch():
    """Test OpenWeather fetcher in mock mode."""
    fetcher = OpenWeatherFetcher(mock_mode=True)

    readings = await fetcher.fetch()

    assert len(readings) > 0
    assert isinstance(readings[0], WeatherReading)
    assert readings[0].source == "openweather"
    assert readings[0].lat is not None
    assert readings[0].lon is not None


@pytest.mark.asyncio
async def test_openweather_name():
    """Test fetcher name."""
    fetcher = OpenWeatherFetcher()
    assert fetcher.name() == "openweather"


@pytest.mark.asyncio
async def test_incois_mock_fetch():
    """Test INCOIS fetcher in mock mode."""
    fetcher = INCOISFetcher(mock_mode=True)

    readings = await fetcher.fetch()

    assert len(readings) > 0
    assert readings[0].source == "incois"


def test_weather_reading_validation():
    """Test WeatherReading model validation."""
    reading = WeatherReading(
        timestamp=datetime.utcnow(),
        lat=18.95,
        lon=72.83,
        source="test",
        wind_speed=10.5,
        mslp=1010.0,
    )

    assert reading.lat == 18.95
    assert reading.lon == 72.83
    assert reading.wind_speed == 10.5
