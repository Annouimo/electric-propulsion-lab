import numpy as np


class Result:
    """Recorded data with a storage-independent named-array access interface."""

    def __init__(self, data: dict[str, np.ndarray]):
        self._data = data

    def __getitem__(self, key: str) -> np.ndarray:
        return self._data[key]


# @label load-result
def load_result(path) -> Result:
    """Load recorded arrays without requiring a live simulation."""
    with np.load(path, allow_pickle=False) as data:
        return Result({key: data[key] for key in data.files})
