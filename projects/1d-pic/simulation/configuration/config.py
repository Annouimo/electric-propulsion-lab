from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Config:
    x: tuple[float, ...]
    v: tuple[tuple[float, float, float], ...]
    weight: float
    dt: float
    duration: float

    # @label step-count
    def resolve_steps(self) -> int:
        if not math.isfinite(self.dt) or self.dt <= 0:
            raise ValueError("dt must be positive and finite")
        if not math.isfinite(self.duration) or self.duration < 0:
            raise ValueError("duration must be nonnegative and finite")
        ratio = self.duration / self.dt
        if not math.isfinite(ratio):
            raise ValueError("invalid number of steps")
        n = round(ratio)
        if not math.isclose(ratio, n, rel_tol=0, abs_tol=1e-9):
            raise ValueError("duration must be an integer multiple of dt")
        return n
