import numpy as np
from particles.motion.free_drift.drift import drift


class Particles:
    """Fixed-size provisional container; no injection or deletion yet."""

    # @label particle-state
    def __init__(self, x, v, weight: float):
        x = np.array(x, dtype=np.float64, copy=True)
        v = np.array(v, dtype=np.float64, copy=True)
        weight = float(weight)

        if x.ndim != 1 or v.shape != (len(x), 3):
            raise ValueError("expected x (N,) and v (N, 3)")
        if not np.isfinite(x).all() or not np.isfinite(v).all():
            raise ValueError("non-finite particle state")
        if not np.isfinite(weight) or weight <= 0:
            raise ValueError("weight must be positive and finite")

        self.x = x
        self.v = v
        self._weight = weight

    @property
    def weights(self):
        return np.broadcast_to(self._weight, self.x.shape)

    # @label particle-advance
    def advance(self, dt: float):
        drift(self.x, self.v, dt)
