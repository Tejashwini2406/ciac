"""Serialize a dummy model into `model_registry/model_v1.pkl`.

Run this script from the repository root to produce a model file the API can load.
"""
import pickle
from pathlib import Path

from model_registry.dummy_model import get_dummy_model


def main():
    out = Path(__file__).parent.parent / "model_registry" / "model_v1.pkl"
    out.parent.mkdir(parents=True, exist_ok=True)
    model = get_dummy_model()
    with open(out, "wb") as f:
        pickle.dump(model, f)
    print(f"Wrote dummy model to {out}")


if __name__ == "__main__":
    main()
