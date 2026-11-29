"""Exact position update for constant velocity (SI units)."""
import numpy as np


def drift(x: np.ndarray, v: np.ndarray, dt: float) -> np.ndarray:
    """Return new x (N,) from x (N,) and v (N, 3); no mutation."""
    return x + v[:, 0] * dt
