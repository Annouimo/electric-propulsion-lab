import numpy as np
import pytest

from tools.physics.particles.agents.particles import ParticleDistribution, ParticleSet


def test_construction():
    p = ParticleSet([1, 2], [[2, 3, 4], [-1, 0, 0]], 5)
    assert len(p) == 2
    assert p.x.shape == (2,)
    assert p.v.shape == (2, 3)
    assert p.weights.shape == (2,)
    assert p.x.dtype == p.v.dtype == p.weights.dtype == np.float64
    np.testing.assert_array_equal(p.x, [1, 2])
    np.testing.assert_array_equal(p.v, [[2, 3, 4], [-1, 0, 0]])
    np.testing.assert_array_equal(p.weights, [5, 5])
    assert p.weights.strides == (0,)
    assert not p.weights.flags.writeable
    with pytest.raises(ValueError):
        p.weights[0] = 1


def test_input_ownership():
    x = np.array([1., 2.])
    v = np.array([[2., 3., 4.], [-1., 0., 0.]])
    p = ParticleSet(x, v, 5)
    assert not np.shares_memory(p.x, x)
    assert not np.shares_memory(p.v, v)
    x[:] = 0
    v[:] = 0
    np.testing.assert_array_equal(p.x, [1, 2])
    np.testing.assert_array_equal(p.v, [[2, 3, 4], [-1, 0, 0]])


def test_in_place_update():
    p = ParticleSet([1, 2], [[2, 3, 4], [-1, 0, 0]], 5)
    x, v = p.x, p.v
    p.x += 1
    p.v *= 2
    assert p.x is x and p.v is v
    np.testing.assert_array_equal(x, [2, 3])
    np.testing.assert_array_equal(v, [[4, 6, 8], [-2, 0, 0]])
    np.testing.assert_array_equal(p.weights, [5, 5])


def test_empty():
    p = ParticleSet([], np.empty((0, 3)), 5)
    assert len(p) == 0
    assert p.x.shape == (0,)
    assert p.v.shape == (0, 3)
    assert p.weights.shape == (0,)


@pytest.mark.parametrize(
    "x, v, weight",
    [
        ([[1]], [[0, 0, 0]], 1),
        ([1], [[0, 0]], 1),
        ([1, 2], [[0, 0, 0]], 1),
        ([], [], 1),
        ([np.nan], [[0, 0, 0]], 1),
        ([1], [[0, np.inf, 0]], 1),
        ([1], [[0, 0, 0]], 0),
        ([1], [[0, 0, 0]], -1),
        ([1], [[0, 0, 0]], np.inf),
        ([1], [[0, 0, 0]], np.nan),
        ([1], [[0, 0, 0]], [1]),
    ],
)
def test_invalid_shape_or_value(x, v, weight):
    with pytest.raises(ValueError):
        ParticleSet(x, v, weight)


@pytest.mark.parametrize(
    "x, v, weight",
    [
        ([1 + 2j], [[0, 0, 0]], 1),
        ([1], [[0, 1j, 0]], 1),
        ([1], [[0, 0, 0]], 1j),
        (["1"], [[0, 0, 0]], 1),
        ([1], [[0, 0, 0]], True),
    ],
)
def test_invalid_numeric_type(x, v, weight):
    with pytest.raises(TypeError):
        ParticleSet(x, v, weight)


@pytest.mark.parametrize("name, column", [("vx", 0), ("vy", 1), ("vz", 2)])
def test_velocity_component(name, column):
    p = ParticleSet([1, 2], [[2, 3, 4], [-1, 0, 5]], 5)
    v = p.v
    component = getattr(p, name)
    assert component.shape == (2,)
    assert component.dtype == np.float64
    assert np.shares_memory(component, v)
    np.testing.assert_array_equal(component, v[:, column])
    expected = v.copy()
    component[0] = 10
    expected[0, column] = 10
    np.testing.assert_array_equal(v, expected)
    setattr(p, name, [-3, 7])
    expected[:, column] = [-3, 7]
    assert p.v is v
    np.testing.assert_array_equal(v, expected)
    np.testing.assert_array_equal(component, [-3, 7])


def test_velocity_component_augmented_assignment():
    p = ParticleSet([1, 2], [[2, 3, 4], [-1, 0, 5]], 5)
    v = p.v
    p.vx += 1
    p.vy *= 2
    p.vz -= 3
    assert p.v is v
    np.testing.assert_array_equal(v, [[3, 6, 1], [0, 0, 2]])


def test_empty_velocity_components():
    p = ParticleSet([], np.empty((0, 3)), 5)
    assert p.vx.shape == p.vy.shape == p.vz.shape == (0,)
    p.vx += 1
    assert p.v.shape == (0, 3)


def test_gaussian_scalar_parameters_match_numpy():
    d = ParticleDistribution.gaussian(0, 1e-3, 0, 1e5)
    rng = np.random.default_rng(42)
    p = ParticleSet.from_distribution(d, 10_000, 2, rng=rng)
    reference = np.random.default_rng(42)
    np.testing.assert_array_equal(p.x, reference.normal(0, 1e-3, 10_000))
    np.testing.assert_array_equal(p.v, reference.normal(0, 1e5, (10_000, 3)))
    np.testing.assert_array_equal(p.weights, 2)
    assert p.x.dtype == p.v.dtype == np.float64


def test_gaussian_vector_parameters_and_independence():
    d = ParticleDistribution.gaussian(2, 0.5, [1, 2, 3], [2, 3, 4])
    x, v = d.sample(60_000, rng=np.random.default_rng(123))
    z = (np.column_stack((x, v)) - [2, 1, 2, 3]) / [0.5, 2, 3, 4]
    np.testing.assert_allclose(z.mean(axis=0), 0, atol=0.02)
    np.testing.assert_allclose(np.cov(z, rowvar=False), np.eye(4), atol=0.025)


def test_distribution_reuse_and_parameter_ownership():
    means = np.array([1., 2., 3.])
    d = ParticleDistribution.gaussian(2, 0, means, 0)
    means[:] = -1
    rng = np.random.default_rng(1)
    a = ParticleSet.from_distribution(d, 3, 2, rng=rng)
    b = ParticleSet.from_distribution(d, 5, 7, rng=rng)
    a.v[:] = 0
    np.testing.assert_array_equal(b.v, np.tile([1, 2, 3], (5, 1)))
    np.testing.assert_array_equal(b.x, 2)
    np.testing.assert_array_equal(b.weights, 7)


def test_empty_sample():
    d = ParticleDistribution.gaussian(0, 1, 0, 1)
    p = ParticleSet.from_distribution(d, 0, 1, rng=np.random.default_rng(0))
    assert p.x.shape == (0,)
    assert p.v.shape == (0, 3)


@pytest.mark.parametrize("params", [
    ([0], 1, 0, 1), (0, -1, 0, 1), (0, 1, [0, 1], 1),
    (0, 1, 0, [1, -1, 1]), (np.inf, 1, 0, 1),
    (0, 1, 0, [1, np.nan, 1]),
])
def test_invalid_distribution_parameters(params):
    with pytest.raises(ValueError):
        ParticleDistribution.gaussian(*params)


@pytest.mark.parametrize("count, error", [
    (-1, ValueError), (1.5, TypeError), (True, TypeError),
])
def test_invalid_sample_count(count, error):
    d = ParticleDistribution.gaussian(0, 1, 0, 1)
    with pytest.raises(error):
        d.sample(count, rng=np.random.default_rng(0))
