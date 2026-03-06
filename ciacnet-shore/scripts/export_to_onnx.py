"""Helper to export trained scikit/LightGBM model to ONNX (if possible).

This script attempts to convert a pickle model at `model_registry/model_v1.pkl`
to `model_registry/model_v1.onnx` using `skl2onnx` if available. If conversion
packages are not installed, the script prints instructions.
"""
import pickle
from pathlib import Path
import sys


MODEL_PICKLE = Path(__file__).parent.parent / "model_registry" / "model_v1.pkl"
MODEL_ONNX = Path(__file__).parent.parent / "model_registry" / "model_v1.onnx"


def main():
    if not MODEL_PICKLE.exists():
        print(f"Pickled model not found: {MODEL_PICKLE}")
        sys.exit(1)

    with open(MODEL_PICKLE, "rb") as f:
        model = pickle.load(f)

    try:
        from skl2onnx import convert_sklearn
        from skl2onnx.common.data_types import FloatTensorType
    except Exception as e:
        print("skl2onnx not installed. To export to ONNX install: pip install skl2onnx")
        sys.exit(2)

    # create fake input type (10 features expected by our predict route)
    initial_type = [("float_input", FloatTensorType([None, 10]))]
    onx = convert_sklearn(model, initial_types=initial_type)
    with open(MODEL_ONNX, "wb") as f:
        f.write(onx.SerializeToString())

    print(f"Exported ONNX model to {MODEL_ONNX}")


if __name__ == "__main__":
    main()
