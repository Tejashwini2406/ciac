"""ONNX runtime inference helper for Pi and edge deployments.

Wraps ONNX Runtime for CPU inference on Raspberry Pi and other edge devices.
Falls back to pickle-based model if ONNX Runtime is unavailable.
"""
import logging
from pathlib import Path
from typing import List, Optional

logger = logging.getLogger(__name__)

_onnx_model = None
_onnx_session = None
ONNX_MODEL_PATH = "/app/model_registry/model_v1.onnx"


def load_onnx_model(model_path: str = ONNX_MODEL_PATH):
    """Load an ONNX model using ONNX Runtime (CPU).
    
    Args:
        model_path: Path to the .onnx file
    
    Returns:
        ONNX session or None if loading fails
    """
    global _onnx_session
    
    try:
        import onnxruntime as rt
        sess = rt.InferenceSession(model_path, providers=["CPUExecutionProvider"])
        logger.info(f"ONNX model loaded: {model_path}")
        return sess
    except ImportError:
        logger.warning("onnxruntime not installed; cannot load ONNX model")
        return None
    except Exception as e:
        logger.warning(f"Failed to load ONNX model: {e}")
        return None


def predict_onnx(features: List[float], session=None) -> Optional[float]:
    """Run inference on ONNX model.
    
    Args:
        features: Input feature vector (list of floats)
        session: ONNX session; if None, loads from default path
    
    Returns:
        Prediction probability (0-1) or None if inference fails
    """
    global _onnx_session
    
    if session is None:
        if _onnx_session is None:
            _onnx_session = load_onnx_model()
        session = _onnx_session
    
    if session is None:
        logger.warning("ONNX session not available")
        return None
    
    try:
        import numpy as np
        input_name = session.get_inputs()[0].name
        input_data = np.array([features], dtype=np.float32)
        output = session.run(None, {input_name: input_data})
        pred = float(output[0][0][1])  # assume binary classifier output
        return pred
    except Exception as e:
        logger.exception(f"ONNX inference failed: {e}")
        return None


def is_onnx_available() -> bool:
    """Check if ONNX Runtime is available on the system."""
    try:
        import onnxruntime  # noqa: F401
        return True
    except ImportError:
        return False
