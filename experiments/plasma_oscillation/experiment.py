from dataclasses import dataclass

import numpy as np

from .agents.pic import E_CHARGE, EPS0, M_E, Mesh, Record


@dataclass(frozen=True)
class Experiment:
    n0: float = 1e15             # m^-3
    length: float = 1e-2         # m
    amplitude: float = 0.01      # k times the displacement amplitude
    cells: int = 63             # periodic grid (odd)
    particles_per_cell: int = 64
    steps_per_period: int = 128
    periods: int = 4

    @property
    def omega_pe(self):
        return np.sqrt(self.n0 * E_CHARGE**2 / (EPS0 * M_E))

    def run(self):
        dt = 2 * np.pi / (self.omega_pe * self.steps_per_period)
        steps = self.periods * self.steps_per_period
        mesh = Mesh(self)
        x = mesh.initial_positions()
        rho, phi, field = mesh.solve(x)
        a = -E_CHARGE / M_E * mesh.gather(x, field)
        v_half = -0.5 * dt * a  # v(0) = 0; initialize v(-dt/2)
        record = Record(self, dt, steps)

        for step in range(steps + 1):
            v = v_half + 0.5 * dt * a  # synchronized observation
            record.observe(step, v, rho, phi, field)
            if step == steps:
                break
            v_half += dt * a
            x = (x + dt * v_half) % self.length
            rho, phi, field = mesh.solve(x)
            a = -E_CHARGE / M_E * mesh.gather(x, field)

        return record
