import numpy as np
from pic1d.kernels.drift import drift


class Particles:
    """Fixed-size provisional container; no injection or deletion yet."""

    def __init__(self, x, v, weight: float):
        self.x = np.array(x, dtype=np.float64, copy=True)
        self.v = np.array(v, dtype=np.float64, copy=True)
        self._weight = float(weight)
        if self.x.ndim != 1 or self.v.shape != (len(self.x), 3):
            raise ValueError("expected x (N,) and v (N, 3)")
        if not np.isfinite(self.x).all() or not np.isfinite(self.v).all():
            raise ValueError("non-finite particle state")
        if not np.isfinite(self._weight) or self._weight <= 0:
            raise ValueError("weight must be positive and finite")

    @property
    def weights(self):
        return np.broadcast_to(self._weight, self.x.shape)

    def advance(self, dt: float):
        self.x[:] = drift(self.x, self.v, dt)
