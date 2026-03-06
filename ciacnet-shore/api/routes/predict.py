"""Inference routes."""
import logging
import pickle
from typing import List, Optional

from fastapi import APIRouter, HTTPException

from api.models import FeatureImportance, PredictRequest, PredictResponse
from cache import get_cache
from config import get_settings

logger = logging.getLogger(__name__)
router = APIRouter()

settings = get_settings()

# Load model at startup
_model = None


def load_model():
    """Load ML model from disk."""
    global _model
    try:
        with open(settings.model_path, "rb") as f:
            _model = pickle.load(f)
        logger.info(f"Model loaded from {settings.model_path}")
    except FileNotFoundError:
        logger.warning(f"Model not found at {settings.model_path}")
        _model = None
    except Exception as e:
        logger.error(f"Error loading model: {e}")
        _model = None


def get_model():
    """Get loaded model."""
    global _model
    if _model is None:
        load_model()
    return _model


def _get_feature_vector(request: PredictRequest) -> Optional[List[float]]:
    """Convert request to feature vector for model."""
    features = [
        request.wind_speed or 0.0,
        request.gust or 0.0,
        request.mslp or 1010.0,
        request.wave_hs or 0.0,
        request.wave_tp or 0.0,
        request.pressure_drop_30m or 0.0,
        request.gust_ratio or 1.0,
        request.wave_steepness or 0.1,
        request.rolling_mean_wind_3h or 0.0,
        request.rolling_mean_mslp_3h or 1010.0,
    ]
    return features


def _get_feature_importances(
    model_proba: float,
) -> List[FeatureImportance]:
    """Get top feature importances for explanation.

    This is a simplified version. With SHAP or LightGBM feature importance,
    we could compute actual importance scores.
    """
    feature_names = [
        "wave_hs",
        "gust",
        "pressure_drop_30m",
        "rolling_mean_wind_3h",
        "gust_ratio",
        "wave_tp",
    ]

    # Mock importance scores
    importances = [
        FeatureImportance(feature="wave_hs", impact=0.35),
        FeatureImportance(feature="gust", impact=0.25),
        FeatureImportance(feature="pressure_drop_30m", impact=0.20),
    ]

    return importances


@router.post("/predict", response_model=PredictResponse)
async def predict(request: PredictRequest) -> PredictResponse:
    """Run prediction on input features."""
    # Create cache key from request features
    cache_key = f"predict:{hash(str(request.dict()))}"
    cache_client = get_cache()

    # Try to get from cache first
    cached_result = cache_client.get(cache_key)
    if cached_result:
        logger.info("Returning prediction from cache")
        return PredictResponse(**cached_result)

    model = get_model()

    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    try:
        # Get feature vector
        features = _get_feature_vector(request)

        # Make prediction
        hazard_prob = float(model.predict([features])[0])

        # Determine label
        if hazard_prob >= settings.alert_critical_threshold:
            label = "critical"
        elif hazard_prob >= settings.alert_warning_threshold:
            label = "warning"
        else:
            label = "safe"

        # Get explanation
        explanation = _get_feature_importances(hazard_prob)

        response = PredictResponse(
            hazard_prob=hazard_prob,
            label=label,
            explanation=explanation,
            timestamp=request.timestamp,
        )

        # Cache the result
        cache_client.set(cache_key, response.dict())
        logger.info("Cached prediction result")

        # Generate alert if hazard detected
        if label in ["warning", "critical"]:
            try:
                from alert_engine import get_alert_engine
                from database import async_session

                alert_engine = get_alert_engine()

                async with async_session() as session:
                    alert_id = await alert_engine.create_alert(
                        boat_id=f"demo_boat_{hash(str(request.lat) + str(request.lon)) % 5 + 1}",
                        lat=request.lat,
                        lon=request.lon,
                        hazard_prob=hazard_prob,
                        model_explanation=[feat.dict() for feat in explanation],
                        session=session,
                    )

                    if alert_id:
                        # Publish alert via MQTT
                        severity, message = alert_engine.classify_hazard(hazard_prob)
                        await alert_engine.publish_alert(
                            boat_id=f"demo_boat_{hash(str(request.lat) + str(request.lon)) % 5 + 1}",
                            alert_id=alert_id,
                            severity=severity,
                            message=message,
                        )

            except Exception as e:
                logger.error(f"Error generating alert: {e}")

        return response

    except Exception as e:
        logger.error(f"Prediction failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
