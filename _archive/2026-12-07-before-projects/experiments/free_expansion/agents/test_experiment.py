from dataclasses import FrozenInstanceError, replace

import numpy as np
import pytest

from experiments.free_expansion import Experiment
from tools.physics.particles import ParticleDistribution


def make_experiment(**kwargs):
    c = Experiment(
        distribution=ParticleDistribution.gaussian(0, 1e-3, 0, 1e5),
        count=16, weight=2, dt=1e-9, steps=5, seed=42,
    )
    return replace(c, **kwargs)


def test_run_matches_initial_sampling_and_analytic_drift():
    e = make_experiment()
    x, v = e.distribution.sample(e.count, rng=np.random.default_rng(e.seed))
    r = e.run()
    time = np.arange(e.steps + 1) * e.dt
    np.testing.assert_array_equal(r.time, time)
    assert r.x.shape == (6, 16)
    assert r.v.shape == (6, 16, 3)
    np.testing.assert_allclose(r.x, x[None, :] + time[:, None] * v[None, :, 0],
                               rtol=1e-13, atol=1e-15)
    np.testing.assert_array_equal(r.v, np.broadcast_to(v, r.v.shape))
    assert r.experiment.weight == 2
    assert r.experiment.dt == e.dt
    assert r.experiment.seed == 42
    assert r.experiment.distribution.x_std == 1e-3


def test_independent_runs_and_record_ownership():
    e = make_experiment()
    first = e.run()
    x = first.x.copy()
    second = e.run()
    np.testing.assert_array_equal(second.x, x)
    second.x[:] = 0
    with pytest.raises(FrozenInstanceError):
        second.experiment.weight = 9
    with pytest.raises(AttributeError):
        second.experiment = replace(e, weight=9)
    assert first.experiment is second.experiment is e
    np.testing.assert_array_equal(first.x, x)
    assert first.experiment.weight == 2
    assert e.weight == 2


def test_observation_does_not_change_state_and_copies_data():
    e = make_experiment()
    state = e.initialize()
    from experiments.free_expansion.agents.record import Record
    record = Record(e)
    x = state.particles.x.copy()
    v = state.particles.v.copy()
    e.observe(state, record)
    np.testing.assert_array_equal(state.particles.x, x)
    np.testing.assert_array_equal(state.particles.v, v)
    assert state.step == 0
    e.advance(state)
    state.particles.v[:] = 0
    np.testing.assert_array_equal(record.x[0], x)
    np.testing.assert_array_equal(record.v[0], v)


def test_zero_steps_and_empty_particle_set():
    r = make_experiment(count=0, steps=0).run()
    np.testing.assert_array_equal(r.time, [0])
    assert r.x.shape == (1, 0)
    assert r.v.shape == (1, 0, 3)


@pytest.mark.parametrize("kwargs,error", [
    ({"steps": -1}, ValueError),
    ({"steps": 1.5}, TypeError),
    ({"steps": True}, TypeError),
    ({"dt": 0}, ValueError),
    ({"dt": np.inf}, ValueError),
])
def test_invalid_time_conditions(kwargs, error):
    with pytest.raises(error):
        make_experiment(**kwargs).run()
