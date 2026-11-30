import numpy as np
import pytest
from pic1d.application.config import Config
from pic1d.application.simulation import initialize
from pic1d.analysis.result import load_result
from pic1d.kernels.drift import drift


def test_kernel():
    x = np.array([1., 2.])
    v = np.array([[2., 3., 4.], [-1., 0., 0.]])
    x_view = x[:]
    v_before = v.copy()
    assert drift(x, v, .5) is None
    np.testing.assert_allclose(x, [2., 1.5])
    np.testing.assert_allclose(x_view, [2., 1.5])
    np.testing.assert_array_equal(v, v_before)


def test_advance_preserves_position_array():
    config = Config((1., 2.), ((2., 3., 4.), (-1., 0., 0.)), 5., .5, 1.)
    sim, _ = initialize(config)
    x = sim.particles.x
    sim.particles.advance(.5)
    assert sim.particles.x is x
    np.testing.assert_allclose(x, [2., 1.5])


def test_history(tmp_path):
    config = Config((0., 1.), ((2., 3., 4.), (-1., 0., 0.)), 5., .1, 1.)
    sim, n = initialize(config)
    sim.run(n)
    path = tmp_path / "run.npz"
    sim.recorder.save(path)
    data = load_result(path)
    np.testing.assert_allclose(data["time"], np.arange(11) * .1)
    np.testing.assert_allclose(data["x"], np.array(config.x) + data["time"][:, None] * np.array(config.v)[:, 0], atol=1e-12)
    np.testing.assert_array_equal(data["v"], np.broadcast_to(config.v, (11, 2, 3)))
    np.testing.assert_array_equal(data["weights"], np.full((11, 2), 5.))
    assert not sim.particles.weights.flags.writeable
    assert data["model"] == "free_drift_demo"


def test_invalid_duration():
    with pytest.raises(ValueError):
        Config((0.,), ((1., 0., 0.),), 1., .1, .15).resolve_steps()
