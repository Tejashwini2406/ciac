"""Feature engineering module."""
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional

import pandas as pd

logger = logging.getLogger(__name__)


class FeatureEngineer:
    """Compute derived features from raw weather data."""

    def __init__(self, window_minutes: int = 30):
        """Initialize feature engineer.

        Args:
            window_minutes: Rolling window size for aggregations
        """
        self.window_minutes = window_minutes

    def compute_features(self, readings: List[Dict]) -> List[Dict]:
        """Compute derived features from readings.

        Args:
            readings: List of raw reading dictionaries

        Returns:
            List of feature dictionaries
        """
        if not readings:
            return []

        # Convert to DataFrame
        df = pd.DataFrame(readings)
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        df = df.sort_values("timestamp")

        features = []

        for idx, row in df.iterrows():
            feature_dict = {
                "timestamp": row["timestamp"],
                "lat": row.get("lat"),
                "lon": row.get("lon"),
                "source": row.get("source"),
            }

            # Copy raw features
            feature_dict["wind_speed"] = row.get("wind_speed")
            feature_dict["gust"] = row.get("gust")
            feature_dict["mslp"] = row.get("mslp")
            feature_dict["wave_hs"] = row.get("wave_hs")
            feature_dict["wave_tp"] = row.get("wave_tp")

            # Computed features
            feature_dict["pressure_drop_30m"] = self._compute_pressure_drop(
                df, idx
            )
            feature_dict["gust_ratio"] = self._compute_gust_ratio(row)
            feature_dict["wave_steepness"] = self._compute_wave_steepness(row)
            feature_dict["rolling_mean_wind_3h"] = self._compute_rolling_wind(
                df, idx
            )
            feature_dict["rolling_mean_mslp_3h"] = self._compute_rolling_mslp(
                df, idx
            )

            features.append(feature_dict)

        return features

    def _compute_pressure_drop(self, df: pd.DataFrame, idx: int) -> Optional[float]:
        """Compute pressure drop over 30 minutes."""
        current_row = df.iloc[idx]
        current_time = current_row["timestamp"]
        window_start = current_time - timedelta(minutes=self.window_minutes)

        previous = df[
            (df["timestamp"] >= window_start) & (df["timestamp"] < current_time)
        ]

        if len(previous) > 0 and "mslp" in previous.columns:
            prev_mslp = previous.iloc[0].get("mslp")
            current_mslp = current_row.get("mslp")
            if prev_mslp and current_mslp:
                return float(prev_mslp - current_mslp)

        return None

    def _compute_gust_ratio(self, row: pd.Series) -> Optional[float]:
        """Compute ratio of gust to wind speed."""
        wind_speed = row.get("wind_speed")
        gust = row.get("gust")

        if wind_speed and wind_speed > 0 and gust:
            return float(gust / wind_speed)

        return None

    def _compute_wave_steepness(self, row: pd.Series) -> Optional[float]:
        """Compute wave steepness (Hs/Tp)."""
        wave_hs = row.get("wave_hs")
        wave_tp = row.get("wave_tp")

        if wave_hs and wave_tp and wave_tp > 0:
            return float(wave_hs / wave_tp)

        return None

    def _compute_rolling_wind(self, df: pd.DataFrame, idx: int) -> Optional[float]:
        """Compute 3-hour rolling mean wind speed."""
        current_row = df.iloc[idx]
        current_time = current_row["timestamp"]
        window_start = current_time - timedelta(hours=3)

        window_data = df[
            (df["timestamp"] >= window_start) & (df["timestamp"] <= current_time)
        ]

        if len(window_data) > 0 and "wind_speed" in window_data.columns:
            return float(window_data["wind_speed"].mean())

        return None

    def _compute_rolling_mslp(self, df: pd.DataFrame, idx: int) -> Optional[float]:
        """Compute 3-hour rolling mean MSLP."""
        current_row = df.iloc[idx]
        current_time = current_row["timestamp"]
        window_start = current_time - timedelta(hours=3)

        window_data = df[
            (df["timestamp"] >= window_start) & (df["timestamp"] <= current_time)
        ]

        if len(window_data) > 0 and "mslp" in window_data.columns:
            return float(window_data["mslp"].mean())

        return None


# Global feature engineer instance
_engineer = FeatureEngineer()


def get_feature_engineer(window_minutes: int = 30) -> FeatureEngineer:
    """Get or create feature engineer."""
    return FeatureEngineer(window_minutes=window_minutes)
