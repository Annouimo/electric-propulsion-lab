import numpy as np


class Particles:
    def __init__(self, x, v, weight):
        x = np.asarray(x)
        v = np.asarray(v)
        weight = np.asarray(weight)

        if x.ndim != 1 or v.shape != (len(x), 3):
            raise ValueError("expected x (N,) and v (N, 3)")
        if weight.ndim != 0:
            raise ValueError("weight must be a scalar")
        if any(a.dtype.kind not in "iuf" for a in (x, v, weight)):
            raise TypeError("particle state must contain real numbers")

        x = np.array(x, dtype=np.float64, copy=True)
        v = np.array(v, dtype=np.float64, copy=True)
        weight = float(weight)
        if not np.isfinite(x).all() or not np.isfinite(v).all():
            raise ValueError("particle state must be finite")
        if not np.isfinite(weight) or weight <= 0:
            raise ValueError("weight must be positive and finite")

        self.x = x
        self.v = v
        self._weight = weight

    def __len__(self):
        return len(self.x)

    @property
    def vx(self):
        return self.v[:, 0]

    @vx.setter
    def vx(self, value):
        self.v[:, 0] = value

    @property
    def vy(self):
        return self.v[:, 1]

    @vy.setter
    def vy(self, value):
        self.v[:, 1] = value

    @property
    def vz(self):
        return self.v[:, 2]

    @vz.setter
    def vz(self, value):
        self.v[:, 2] = value

    @property
    def weights(self):
        return np.broadcast_to(self._weight, (len(self),))
