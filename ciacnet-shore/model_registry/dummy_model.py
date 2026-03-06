"""Lightweight dummy model used for local development and tests.

The model implements a `predict` method that accepts a 2D array-like
and returns a list of probabilities between 0 and 1.
"""
from typing import Iterable, List


class DummyModel:
    """Simple deterministic model for demo purposes."""

    def predict(self, X: Iterable[Iterable[float]]) -> List[float]:
        # Very simple scoring: average of normalized features
        out = []
        for row in X:
            try:
                vals = list(row)
                if not vals:
                    out.append(0.0)
                    continue
                s = sum(float(v) for v in vals)
                # normalize roughly to 0-1 using a soft cap
                score = min(1.0, s / (len(vals) * 20.0))
                out.append(score)
            except Exception:
                out.append(0.0)
        return out


def get_dummy_model():
    return DummyModel()
