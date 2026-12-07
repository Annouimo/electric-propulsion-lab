import numpy as np


class Record:
    def __init__(self, experiment):
        self._experiment = experiment
        self._time = []
        self._x = []
        self._v = []

    @property
    def experiment(self):
        return self._experiment

    def add(self, time, x, v):
        self._time.append(float(time))
        self._x.append(x.copy())
        self._v.append(v.copy())

    @property
    def time(self):
        return np.asarray(self._time, dtype=np.float64)

    @property
    def x(self):
        return np.asarray(self._x, dtype=np.float64).reshape(
            len(self._time), self.experiment.count
        )

    @property
    def v(self):
        return np.asarray(self._v, dtype=np.float64).reshape(
            len(self._time), self.experiment.count, 3
        )
