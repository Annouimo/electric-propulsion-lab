import numpy as np


class Recorder:
    """Small demonstration only: keep independent copies of each snapshot."""

    def __init__(self):
        self.times = []
        self.positions = []
        self.velocities = []
        self.weights = []

    # @label snapshot-copy
    def record(self, time, x, v, weights):
        self.times.append(time)
        self.positions.append(x.copy())
        self.velocities.append(v.copy())
        self.weights.append(weights.copy())

    def save(self, path):
        np.savez(path, time=self.times, x=self.positions,
                 v=self.velocities, weights=self.weights,
                 model="free_drift_demo", units="SI")
