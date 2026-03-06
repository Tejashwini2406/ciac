"""Data fetcher interfaces and implementations."""
import asyncio
import json
import logging
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Dict, List, Optional

import aiohttp
import requests
from pydantic import BaseModel

logger = logging.getLogger(__name__)


class WeatherReading(BaseModel):
    """Weather data reading."""

    timestamp: datetime
    lat: float
    lon: float
    source: str
    wind_speed: Optional[float] = None
    gust: Optional[float] = None
    mslp: Optional[float] = None
    wave_hs: Optional[float] = None
    wave_tp: Optional[float] = None
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    precipitation: Optional[float] = None
    raw_data: Optional[Dict] = None


class DataFetcher(ABC):
    """Abstract base class for data fetchers."""

    @abstractmethod
    async def fetch(self) -> List[WeatherReading]:
        """Fetch data and return readings."""
        pass

    @abstractmethod
    def name(self) -> str:
        """Return fetcher name."""
        pass


class OpenWeatherFetcher(DataFetcher):
    """Fetch data from OpenWeather OneCall API."""

    def __init__(self, api_key: Optional[str] = None, mock_mode: bool = True):
        """Initialize fetcher.

        Args:
            api_key: OpenWeather API key
            mock_mode: If True, return mock data instead of calling API
        """
        self.api_key = api_key
        self.mock_mode = mock_mode or not api_key
        self.base_url = "https://api.openweathermap.org/data/3.0/onecall"
        # Mumbai coordinates
        self.lat = 18.9520
        self.lon = 72.8296

    def name(self) -> str:
        """Return fetcher name."""
        return "openweather"

    async def fetch(self) -> List[WeatherReading]:
        """Fetch weather data."""
        if self.mock_mode:
            return self._get_mock_data()

        try:
            async with aiohttp.ClientSession() as session:
                params = {
                    "lat": self.lat,
                    "lon": self.lon,
                    "appid": self.api_key,
                    "units": "metric",
                }
                async with session.get(self.base_url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._parse_response(data)
                    else:
                        logger.error(
                            f"OpenWeather API returned {response.status}"
                        )
                        return self._get_mock_data()
        except Exception as e:
            logger.error(f"Error fetching from OpenWeather: {e}")
            return self._get_mock_data()

    def _parse_response(self, data: Dict) -> List[WeatherReading]:
        """Parse OpenWeather API response."""
        readings = []
        current = data.get("current", {})

        reading = WeatherReading(
            timestamp=datetime.utcnow(),
            lat=self.lat,
            lon=self.lon,
            source="openweather",
            wind_speed=current.get("wind_speed"),
            gust=current.get("wind_gust"),
            mslp=current.get("pressure"),
            temperature=current.get("temp"),
            humidity=current.get("humidity"),
            precipitation=current.get("rain", {}).get("1h"),
            raw_data=current,
        )
        readings.append(reading)
        return readings

    def _get_mock_data(self) -> List[WeatherReading]:
        """Return mock weather data for testing."""
        return [
            WeatherReading(
                timestamp=datetime.utcnow(),
                lat=18.9520,
                lon=72.8296,
                source="openweather",
                wind_speed=12.5,
                gust=18.3,
                mslp=1008.5,
                temperature=28.5,
                humidity=75,
                precipitation=0.0,
            ),
            WeatherReading(
                timestamp=datetime.utcnow(),
                lat=19.0176,
                lon=72.8479,
                source="openweather",
                wind_speed=11.2,
                gust=16.5,
                mslp=1009.2,
                temperature=27.8,
                humidity=72,
                precipitation=0.0,
            ),
        ]


class INCOISFetcher(DataFetcher):
    """Fetch ocean data from INCOIS (mock implementation)."""

    def __init__(self, mock_mode: bool = True):
        """Initialize fetcher."""
        self.mock_mode = mock_mode
        self.base_url = "https://www.incois.gov.in"

    def name(self) -> str:
        """Return fetcher name."""
        return "incois"

    async def fetch(self) -> List[WeatherReading]:
        """Fetch ocean wave data."""
        if self.mock_mode:
            return self._get_mock_data()

        try:
            # Placeholder for actual INCOIS API call
            return self._get_mock_data()
        except Exception as e:
            logger.error(f"Error fetching from INCOIS: {e}")
            return self._get_mock_data()

    def _get_mock_data(self) -> List[WeatherReading]:
        """Return mock ocean data."""
        return [
            WeatherReading(
                timestamp=datetime.utcnow(),
                lat=18.9520,
                lon=72.8296,
                source="incois",
                wave_hs=1.8,
                wave_tp=6.5,
                mslp=1008.5,
            ),
            WeatherReading(
                timestamp=datetime.utcnow(),
                lat=19.0176,
                lon=72.8479,
                source="incois",
                wave_hs=1.5,
                wave_tp=6.2,
                mslp=1009.2,
            ),
        ]


class IMDFetcher(DataFetcher):
    """Fetch weather data from Indian Meteorological Department."""

    def __init__(self, api_key: Optional[str] = None, mock_mode: bool = True):
        """Initialize fetcher.

        Args:
            api_key: IMD API key (if available)
            mock_mode: If True, return mock data instead of calling API
        """
        self.api_key = api_key
        self.mock_mode = mock_mode or not api_key
        # IMD data is often available via government portals or APIs
        # For now, using a placeholder URL - would need actual IMD API endpoint
        self.base_url = "https://api.imd.gov.in"  # Placeholder
        # Mumbai coordinates
        self.lat = 18.9520
        self.lon = 72.8296

    def name(self) -> str:
        """Return fetcher name."""
        return "imd"

    async def fetch(self) -> List[WeatherReading]:
        """Fetch weather data from IMD."""
        if self.mock_mode:
            return self._get_mock_data()

        try:
            async with aiohttp.ClientSession() as session:
                # IMD API structure would need to be determined
                # This is a placeholder implementation
                params = {
                    "lat": self.lat,
                    "lon": self.lon,
                    "key": self.api_key,
                }
                async with session.get(f"{self.base_url}/weather", params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._parse_response(data)
                    else:
                        logger.error(f"IMD API returned {response.status}")
                        return self._get_mock_data()
        except Exception as e:
            logger.error(f"Error fetching from IMD: {e}")
            return self._get_mock_data()

    def _parse_response(self, data: Dict) -> List[WeatherReading]:
        """Parse IMD API response."""
        readings = []
        # Parse actual IMD data structure here
        # This is placeholder parsing
        current = data.get("current", {})

        reading = WeatherReading(
            timestamp=datetime.utcnow(),
            lat=self.lat,
            lon=self.lon,
            source="imd",
            wind_speed=current.get("wind_speed"),
            gust=current.get("wind_gust"),
            mslp=current.get("pressure"),
            temperature=current.get("temperature"),
            humidity=current.get("humidity"),
            precipitation=current.get("rainfall"),
            raw_data=current,
        )
        readings.append(reading)
        return readings

    def _get_mock_data(self) -> List[WeatherReading]:
        """Return mock IMD weather data for testing."""
        return [
            WeatherReading(
                timestamp=datetime.utcnow(),
                lat=18.9520,
                lon=72.8296,
                source="imd",
                wind_speed=15.2,
                gust=22.1,
                mslp=1005.8,
                temperature=29.3,
                humidity=78,
                precipitation=2.5,
            ),
            WeatherReading(
                timestamp=datetime.utcnow(),
                lat=19.0176,
                lon=72.8479,
                source="imd",
                wind_speed=14.8,
                gust=21.5,
                mslp=1006.2,
                temperature=28.9,
                humidity=76,
                precipitation=1.8,
            ),
        ]


class FetcherManager:
    """Manage multiple data fetchers."""

    def __init__(self, fetchers: Optional[List[DataFetcher]] = None):
        """Initialize with list of fetchers."""
        self.fetchers = fetchers or []

    def add_fetcher(self, fetcher: DataFetcher):
        """Add a fetcher."""
        self.fetchers.append(fetcher)

    async def fetch_all(self) -> List[WeatherReading]:
        """Fetch data from all fetchers."""
        tasks = [fetcher.fetch() for fetcher in self.fetchers]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        all_readings = []
        for result in results:
            if isinstance(result, list):
                all_readings.extend(result)
            elif isinstance(result, Exception):
                logger.error(f"Fetcher failed: {result}")

        return all_readings


def create_default_fetchers(mock_mode: bool = True) -> FetcherManager:
    """Create fetcher manager with default fetchers."""
    manager = FetcherManager()
    manager.add_fetcher(OpenWeatherFetcher(mock_mode=mock_mode))
    manager.add_fetcher(INCOISFetcher(mock_mode=mock_mode))
    manager.add_fetcher(IMDFetcher(mock_mode=mock_mode))
    return manager
