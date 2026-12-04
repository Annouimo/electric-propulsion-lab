from dataclasses import replace

import numpy as np
import pytest

from ..experiment import Experiment
from .pic import E_CHARGE, EPS0, Mesh
from .run import summarize


def test_cic_periodic_weights():
    mesh = Mesh(Experiment(cells=5, particles_per_cell=1))
    x = np.array([0.25, 4.75, -0.25]) * mesh.dx
    density = mesh.deposit(x) * mesh.dx / mesh.weight_per_area
    np.testing.assert_allclose(density, [2.25, 0.25, 0, 0, 0.5])
    field = np.arange(5, dtype=float)
    np.testing.assert_allclose(mesh.gather(x, field), [0.25, 1, 1])
    assert np.dot(density, field) == pytest.approx(np.sum(mesh.gather(x, field)))


def test_poisson_analytic_and_neutrality():
    mesh = Mesh(Experiment())
    k = 3 * mesh.k1
    rho0 = E_CHARGE * mesh.n0 * 0.02
    rho = rho0 * np.cos(k * mesh.nodes)
    phi, field = mesh.poisson(rho)
    np.testing.assert_allclose(phi, rho0 / (EPS0*k*k) * np.cos(k*mesh.nodes), atol=1e-12)
    np.testing.assert_allclose(field, rho0 / (EPS0*k) * np.sin(k*mesh.nodes), atol=1e-10)
    with pytest.raises(ValueError, match="Non-neutral"):
        mesh.poisson(rho + rho0)


def test_uniform_cold_equilibrium():
    e = Experiment(amplitude=0, periods=1)
    r = e.run()
    assert np.max(np.abs(r.rho)) < 1e-10 * E_CHARGE * e.n0
    assert np.max(np.abs(r.field)) < 1e-7
    assert np.max(r.kinetic) < 1e-25


def test_short_linear_oscillation_and_refinement():
    e = Experiment()
    r = e.run()
    s = summarize(r)
    expected = E_CHARGE * e.n0 * e.amplitude / (EPS0 * 2*np.pi/e.length)
    assert r.mode[0] == pytest.approx(expected, rel=0.002)
    assert r.kinetic[0] == 0
    assert abs(s["frequency_error_percent"]) < 0.2
    assert s["mode_rms_error"] < 0.015
    assert s["max_energy_error_percent"] < 0.1
    assert s["max_charge_residual"] < 1e-12
    fine_time = summarize(replace(e, steps_per_period=256).run())
    assert fine_time["max_energy_error_percent"] < s["max_energy_error_percent"] / 3
    fine_grid = summarize(replace(e, cells=127, particles_per_cell=32).run())
    assert fine_grid["mode_rms_error"] < s["mode_rms_error"] / 3
