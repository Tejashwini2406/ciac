"""Smoke test to load the model and run a dummy prediction."""
import pickle
from pathlib import Path

MODEL_PATHS = [
    Path(__file__).parent.parent / "model_registry" / "model_v1.pkl",
    Path("/app/model_registry/model_v1.pkl"),
]


def main():
    model_path = None
    for p in MODEL_PATHS:
        if p.exists():
            model_path = p
            break

    if model_path is None:
        print("Model file not found. Try running: python3 scripts/serialize_dummy_model.py")
        return

    with open(model_path, "rb") as f:
        model = pickle.load(f)

    # sample feature vector (10 features as expected by predict._get_feature_vector)
    features = [10.0, 12.0, 1010.0, 1.2, 6.0, 0.0, 1.3, 0.2, 9.0, 1006.0]
    pred = model.predict([features])
    print(f"Model prediction for sample features: {pred}")


if __name__ == "__main__":
    main()
