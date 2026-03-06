"""Model training script."""
import json
import logging
import pickle
from pathlib import Path
from typing import Dict, List, Tuple

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.metrics import f1_score, roc_auc_score, roc_curve
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

logger = logging.getLogger(__name__)

# Create model registry directory inside the repository
MODEL_REGISTRY_DIR = Path(__file__).parent / "model_registry"
MODEL_REGISTRY_DIR.mkdir(exist_ok=True)


async def generate_training_data_from_fetchers(n_samples: int = 500) -> Tuple[pd.DataFrame, pd.Series]:
    """Generate training data from real weather data fetchers.

    Args:
        n_samples: Number of samples to generate

    Returns:
        Features DataFrame and target Series (0/1 for safe/hazard)
    """
    from data_fetchers import create_default_fetchers

    logger.info("Fetching real weather data for training...")
    fetcher_manager = create_default_fetchers(mock_mode=False)  # Try real data first
    readings = await fetcher_manager.fetch_all()

    if not readings:
        logger.warning("No real data available, falling back to synthetic data")
        return generate_synthetic_training_data(n_samples)

    # Convert readings to DataFrame
    data_list = []
    for reading in readings:
        data_list.append({
            "wind_speed": reading.wind_speed or np.random.uniform(5, 25),
            "gust": reading.gust or np.random.uniform(8, 35),
            "mslp": reading.mslp or np.random.uniform(990, 1020),
            "wave_hs": reading.wave_hs or np.random.uniform(0.5, 4.0),
            "wave_tp": reading.wave_tp or np.random.uniform(5, 12),
            "temperature": reading.temperature or np.random.uniform(20, 35),
            "humidity": reading.humidity or np.random.uniform(50, 90),
            "precipitation": reading.precipitation or np.random.uniform(0, 10),
        })

    # If we have fewer readings than needed, augment with synthetic data
    while len(data_list) < n_samples:
        # Generate synthetic data based on real data patterns
        base_reading = np.random.choice(data_list)
        synthetic = {
            "wind_speed": base_reading["wind_speed"] + np.random.normal(0, 2),
            "gust": base_reading["gust"] + np.random.normal(0, 3),
            "mslp": base_reading["mslp"] + np.random.normal(0, 5),
            "wave_hs": base_reading["wave_hs"] + np.random.normal(0, 0.5),
            "wave_tp": base_reading["wave_tp"] + np.random.normal(0, 1),
            "temperature": base_reading["temperature"] + np.random.normal(0, 2),
            "humidity": base_reading["humidity"] + np.random.normal(0, 5),
            "precipitation": max(0, base_reading["precipitation"] + np.random.normal(0, 1)),
        }
        data_list.append(synthetic)

    # Take only n_samples
    data_list = data_list[:n_samples]
    X = pd.DataFrame(data_list)

    # Add derived features
    X["pressure_drop_30m"] = np.random.uniform(-5, 5, len(X))  # Would need time series data
    X["gust_ratio"] = X["gust"] / X["wind_speed"]
    X["wave_steepness"] = X["wave_hs"] / X["wave_tp"]
    X["rolling_mean_wind_3h"] = X["wind_speed"] + np.random.normal(0, 1, len(X))  # Placeholder
    X["rolling_mean_mslp_3h"] = X["mslp"] + np.random.normal(0, 2, len(X))  # Placeholder

    # Create target: hazardous if high waves, low pressure, strong winds
    hazard_score = (
        (X["wave_hs"] > 2.5) * 0.4
        + (X["mslp"] < 1000) * 0.3
        + (X["gust"] > 20) * 0.3
    )
    y = (hazard_score > 0.5).astype(int)

    # Add some noise to make it more realistic
    flip_idx = np.random.choice(len(X), size=len(X) // 10, replace=False)
    y.iloc[flip_idx] = 1 - y.iloc[flip_idx]

    logger.info(f"Generated training data from {len(readings)} real readings + synthetic augmentation")
    return X, y


def generate_synthetic_training_data(n_samples: int = 500) -> Tuple[pd.DataFrame, pd.Series]:
    """Generate synthetic training data for demo purposes (fallback).

    Args:
        n_samples: Number of samples to generate

    Returns:
        Features DataFrame and target Series (0/1 for safe/hazard)
    """
    np.random.seed(42)

    data = {
        "wind_speed": np.random.uniform(5, 25, n_samples),
        "gust": np.random.uniform(8, 35, n_samples),
        "mslp": np.random.uniform(990, 1020, n_samples),
        "wave_hs": np.random.uniform(0.5, 4.0, n_samples),
        "wave_tp": np.random.uniform(5, 12, n_samples),
        "pressure_drop_30m": np.random.uniform(-5, 5, n_samples),
        "gust_ratio": np.random.uniform(1.2, 2.0, n_samples),
        "wave_steepness": np.random.uniform(0.1, 0.5, n_samples),
        "rolling_mean_wind_3h": np.random.uniform(5, 20, n_samples),
        "rolling_mean_mslp_3h": np.random.uniform(995, 1015, n_samples),
    }

    X = pd.DataFrame(data)

    # Create target: hazardous if high waves, low pressure, strong winds
    hazard_score = (
        (X["wave_hs"] > 2.5) * 0.4
        + (X["mslp"] < 1000) * 0.3
        + (X["gust"] > 20) * 0.3
    )
    y = (hazard_score > 0.5).astype(int)

    # Make it more realistic: add some noise
    flip_idx = np.random.choice(n_samples, size=n_samples // 10, replace=False)
    y.iloc[flip_idx] = 1 - y.iloc[flip_idx]

    return X, y


def train_model(
    X_train: pd.DataFrame,
    y_train: pd.Series,
    X_val: pd.DataFrame,
    y_val: pd.Series,
) -> lgb.Booster:
    """Train LightGBM model.

    Args:
        X_train: Training features
        y_train: Training labels
        X_val: Validation features
        y_val: Validation labels

    Returns:
        Trained LightGBM model
    """
    train_data = lgb.Dataset(X_train, label=y_train)
    val_data = lgb.Dataset(X_val, label=y_val, reference=train_data)

    params = {
        "objective": "binary",
        "metric": "auc",
        "num_leaves": 31,
        "learning_rate": 0.05,
        "feature_fraction": 0.8,
        "bagging_fraction": 0.8,
        "bagging_freq": 5,
        "verbose": 0,
    }

    model = lgb.train(
        params,
        train_data,
        num_boost_round=100,
        valid_sets=[val_data],
        callbacks=[lgb.early_stopping(10), lgb.log_evaluation(10)],
    )

    return model


def evaluate_model(
    model: lgb.Booster, X_test: pd.DataFrame, y_test: pd.Series
) -> Dict[str, float]:
    """Evaluate model performance.

    Args:
        model: Trained model
        X_test: Test features
        y_test: Test labels

    Returns:
        Dictionary of metrics
    """
    y_pred_proba = model.predict(X_test)
    y_pred = (y_pred_proba > 0.5).astype(int)

    auc = roc_auc_score(y_test, y_pred_proba)
    f1 = f1_score(y_test, y_pred)

    metrics = {
        "auc": float(auc),
        "f1": float(f1),
        "samples": len(y_test),
    }

    logger.info(f"Model metrics: {metrics}")
    return metrics


def save_model(model: lgb.Booster, version: str = "v1") -> Path:
    """Save model to registry.

    Args:
        model: Trained model
        version: Model version string

    Returns:
        Path to saved model
    """
    model_path = MODEL_REGISTRY_DIR / f"model_{version}.pkl"

    with open(model_path, "wb") as f:
        pickle.dump(model, f)

    logger.info(f"Model saved to {model_path}")
    return model_path


def save_metrics(metrics: Dict, version: str = "v1") -> Path:
    """Save training metrics.

    Args:
        metrics: Metrics dictionary
        version: Model version string

    Returns:
        Path to metrics file
    """
    metrics_path = MODEL_REGISTRY_DIR / f"metrics_{version}.json"

    with open(metrics_path, "w") as f:
        json.dump(metrics, f, indent=2)

    logger.info(f"Metrics saved to {metrics_path}")
    return metrics_path


async def main():
    """Main training pipeline."""
    logging.basicConfig(level=logging.INFO)

    logger.info("Starting model training...")

    # Try to generate data from real fetchers first
    try:
        X, y = await generate_training_data_from_fetchers(n_samples=500)
    except Exception as e:
        logger.warning(f"Failed to fetch real data: {e}, falling back to synthetic")
        X, y = generate_synthetic_training_data(n_samples=500)

    # Split data
    X_train, X_temp, y_train, y_temp = train_test_split(
        X, y, test_size=0.3, random_state=42
    )
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp, y_temp, test_size=0.5, random_state=42
    )

    logger.info(f"Train: {len(X_train)}, Val: {len(X_val)}, Test: {len(X_test)}")

    # Train model
    logger.info("Training LightGBM model...")
    model = train_model(X_train, y_train, X_val, y_val)

    # Evaluate
    logger.info("Evaluating model...")
    metrics = evaluate_model(model, X_test, y_test)

    # Save model and metrics
    model_path = save_model(model)
    metrics_path = save_metrics(metrics)

    logger.info(f"Training complete!")
    logger.info(f"Model: {model_path}")
    logger.info(f"Metrics: {metrics_path}")
    logger.info(f"Metrics: {json.dumps(metrics, indent=2)}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
