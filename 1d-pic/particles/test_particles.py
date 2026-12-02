import numpy as np
import pytest

from particles.particles import Particles


def test_construction():
    p = Particles.from_uniform_weight([1, 2], [[2, 3, 4], [-1, 0, 0]], 5)
    assert len(p) == 2
    assert p.x.shape == (2,)
    assert p.v.shape == (2, 3)
    assert p.weights.shape == (2,)
    assert p.x.dtype == p.v.dtype == p.weights.dtype == np.float64
    np.testing.assert_array_equal(p.x, [1, 2])
    np.testing.assert_array_equal(p.v, [[2, 3, 4], [-1, 0, 0]])
    np.testing.assert_array_equal(p.weights, [5, 5])
    assert not p.weights.flags.writeable
    with pytest.raises(ValueError):
        p.weights[0] = 1


def test_input_ownership():
    x = np.array([1., 2.])
    v = np.array([[2., 3., 4.], [-1., 0., 0.]])
    p = Particles.from_uniform_weight(x, v, 5)
    assert not np.shares_memory(p.x, x)
    assert not np.shares_memory(p.v, v)
    x[:] = 0
    v[:] = 0
    np.testing.assert_array_equal(p.x, [1, 2])
    np.testing.assert_array_equal(p.v, [[2, 3, 4], [-1, 0, 0]])


def test_in_place_update():
    p = Particles.from_uniform_weight([1, 2], [[2, 3, 4], [-1, 0, 0]], 5)
    x, v = p.x, p.v
    p.x += 1
    p.v *= 2
    assert p.x is x and p.v is v
    np.testing.assert_array_equal(x, [2, 3])
    np.testing.assert_array_equal(v, [[4, 6, 8], [-2, 0, 0]])
    np.testing.assert_array_equal(p.weights, [5, 5])


def test_empty():
    p = Particles.from_uniform_weight([], np.empty((0, 3)), 5)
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
        Particles.from_uniform_weight(x, v, weight)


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
        Particles.from_uniform_weight(x, v, weight)
