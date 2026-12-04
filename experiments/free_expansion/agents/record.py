from dataclasses import asdict

import numpy as np


class Record:
    def __init__(self, experiment):
        self.parameters = asdict(experiment)
        self._time = []
        self._x = []
        self._v = []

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
            len(self._time), self.parameters["count"]
        )

    @property
    def v(self):
        return np.asarray(self._v, dtype=np.float64).reshape(
            len(self._time), self.parameters["count"], 3
        )
