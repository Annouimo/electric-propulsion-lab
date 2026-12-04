from dataclasses import dataclass
import operator

import numpy as np


def _parameter(value, shape, name, *, nonnegative=False):
    a = np.asarray(value)
    if a.dtype.kind not in "iuf":
        raise TypeError(f"{name} must contain real numbers")
    if a.shape not in ((), shape):
        raise ValueError(f"invalid shape for {name}")
    a = np.broadcast_to(np.asarray(a, dtype=np.float64), shape)
    if not np.isfinite(a).all() or (nonnegative and (a < 0).any()):
        raise ValueError(f"invalid value for {name}")
    return float(a) if shape == () else tuple(map(float, a))


@dataclass(frozen=True)
class ParticleDistribution:
    """Normalized 1D3V phase-space distribution; currently independent Gaussian."""

    x_mean: float
    x_std: float
    v_mean: float | tuple[float, float, float]
    v_std: float | tuple[float, float, float]

    def __post_init__(self):
        for name, shape in (("x_mean", ()), ("x_std", ()),
                            ("v_mean", (3,)), ("v_std", (3,))):
            object.__setattr__(
                self, name,
                _parameter(getattr(self, name), shape, name,
                           nonnegative=name.endswith("_std")),
            )

    @classmethod
    def gaussian(cls, x_mean, x_std, v_mean, v_std):
        return cls(x_mean, x_std, v_mean, v_std)

    def sample(self, count, *, rng):
        if isinstance(count, (bool, np.bool_)):
            raise TypeError("count must be an integer")
        count = operator.index(count)
        if count < 0:
            raise ValueError("count must be nonnegative")
        x = rng.normal(self.x_mean, self.x_std, size=count)
        v = rng.normal(self.v_mean, self.v_std, size=(count, 3))
        return x, v


class ParticleSet:
    @classmethod
    def from_distribution(cls, distribution: ParticleDistribution, count, weight, *, rng):
        x, v = distribution.sample(count, rng=rng)
        return cls(x, v, weight)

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
