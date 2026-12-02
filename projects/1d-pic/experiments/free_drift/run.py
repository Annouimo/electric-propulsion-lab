from pathlib import Path
import numpy as np
from simulation.configuration.config import Config
from simulation.loop.simulation import initialize
from diagnostics.result.result import load_result


if __name__ == "__main__":
    config = Config(x=(0.0, 1.0), v=((2.0, 0.0, 0.0), (-1.0, 3.0, 0.0)),
                    weight=1.0, dt=0.1, duration=1.0)
    simulation, n_steps = initialize(config)
    simulation.run(n_steps)
    path = Path("runs/free_drift.npz")
    path.parent.mkdir(parents=True, exist_ok=True)
    simulation.recorder.save(path)
    result = load_result(path)
    expected = np.asarray(config.x) + result["time"][:, None] * np.asarray(config.v)[:, 0]
    np.testing.assert_allclose(result["x"], expected, rtol=0, atol=1e-12)
    print(f"Free drift only: {len(result['time'])} snapshots; analytic check passed; {path}")
