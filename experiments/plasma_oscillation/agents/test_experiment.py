from dataclasses import replace

import numpy as np
import pytest

from experiments.plasma_oscillation.experiment import Experiment, E_CHARGE
from experiments.plasma_oscillation.run import analyze
from tools.physics.methods.periodic_pic import deposit, gather, solve


def test_periodic_cic_and_gather():
    x = np.array([0.25, 3.75, 4.0])
    q = np.array([2., 4., 1.])
    rho = deposit(x, q, 4., 4, 2.)
    np.testing.assert_allclose(rho, [2.75, .25, 0., .5])
    assert np.sum(rho) * 2 == np.sum(q)
    f = np.array([0., 4., 8., 12.])
    np.testing.assert_allclose(gather(x, f, 4.), [1., 3., 0.])
    assert np.dot(rho, f) * 2 == np.dot(q, gather(x, f, 4.))


def test_poisson_manufactured_solution_and_neutrality():
    cells, length, epsilon = 32, 2., 3.
    dx = length / cells
    phase = 2 * np.pi * np.arange(cells) / cells
    phi = np.cos(phase)
    rho = epsilon * (2 * phi - np.roll(phi, 1) - np.roll(phi, -1)) / dx**2
    actual, electric = solve(rho, length, epsilon)
    np.testing.assert_allclose(actual, phi, atol=1e-13)
    np.testing.assert_allclose(electric, np.sin(phase) * np.sin(2*np.pi/cells) / dx, atol=1e-13)
    with pytest.raises(ValueError):
        solve(rho + 1, length, epsilon)


def test_initial_sync_and_observation_ownership():
    e = Experiment()
    state = e.initialize()
    np.testing.assert_allclose(state.particles.vx + .5 * e.dt * e.acceleration(state), 0, atol=1e-12)
    x = state.particles.x.copy()
    v = state.particles.v.copy()
    frame = e.observe(state)
    np.testing.assert_array_equal(state.particles.x, x)
    np.testing.assert_array_equal(state.particles.v, v)
    assert state.step == 0
    assert frame[3] == 0
    state.rho[:] = 0
    assert np.any(frame[0] != 0)


def test_cold_plasma_frequency_energy_and_grid_refinement():
    e = Experiment()
    r = e.run()
    a = analyze(r)
    assert r.rho.shape == (e.steps + 1, e.cells)
    np.testing.assert_allclose(r.time, np.arange(e.steps + 1)*e.dt)
    assert a['max_charge_residual'] < 1e-12
    assert abs(a['omega_ratio'] - 1) < .005
    assert a['max_energy_drift'] < .01
    assert np.all(r.rho <= E_CHARGE * e.density)
    fine = analyze(replace(e, cells=128).run())
    assert abs(fine['omega_ratio'] - 1) < abs(a['omega_ratio'] - 1)
