"""Exact position update for constant velocity (SI units)."""
import numpy as np


def drift(x: np.ndarray, v: np.ndarray, dt: float) -> None:
    """Update writable float x (N,) in place; read v (N, 3) without modifying it.

    x and v must not share memory. Positions, velocities and dt use SI units.
    """
    # @label position-update
    x += v[:, 0] * dt
