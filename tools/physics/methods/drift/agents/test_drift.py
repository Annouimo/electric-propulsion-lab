import numpy as np

from tools.physics.methods.drift.drift import drift
from tools.physics.particles.agents.particles import ParticleSet


def test_analytic_solution_and_in_place_update():
    p = ParticleSet([0.2, 0.8, 2.4, 3.0],
                  [[0.4, 5, -8], [0.15, -3, 4], [-0.35, 8, 2], [0, 7, -1]], 5)
    x, v = p.x, p.v
    initial_v = v.copy()
    initial_weights = p.weights.copy()
    assert drift(p, 2.0) is None
    assert p.x is x and p.v is v
    np.testing.assert_allclose(x, [1.0, 1.1, 1.7, 3.0], rtol=1e-14, atol=1e-14)
    np.testing.assert_array_equal(v, initial_v)
    np.testing.assert_array_equal(p.weights, initial_weights)
    assert len(p) == 4


def test_composition():
    x = [0.2, -1.4]
    v = [[0.7, 5, -8], [-0.3, -3, 4]]
    a = ParticleSet(x, v, 2)
    b = ParticleSet(x, v, 2)
    drift(a, 0.3)
    drift(a, 0.4)
    drift(b, 0.7)
    np.testing.assert_allclose(a.x, b.x, rtol=1e-14, atol=1e-14)


def test_time_reversal():
    p = ParticleSet([0.2, -1.4], [[0.7, 5, -8], [-0.3, -3, 4]], 2)
    initial_x = p.x.copy()
    drift(p, 0.3)
    drift(p, -0.3)
    np.testing.assert_allclose(p.x, initial_x, rtol=1e-14, atol=1e-14)


def test_zero_interval():
    p = ParticleSet([1, -2], [[0.7, 5, -8], [-0.3, -3, 4]], 2)
    drift(p, 0.0)
    np.testing.assert_array_equal(p.x, [1, -2])


def test_empty():
    p = ParticleSet([], np.empty((0, 3)), 2)
    drift(p, 0.7)
    assert len(p) == 0
    assert p.x.shape == (0,)
