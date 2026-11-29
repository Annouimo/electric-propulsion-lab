import numpy as np


def load_result(path):
    """Load recorded arrays without requiring a live simulation."""
    with np.load(path, allow_pickle=False) as data:
        return {key: data[key] for key in data.files}
