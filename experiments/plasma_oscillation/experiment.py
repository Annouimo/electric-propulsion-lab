from dataclasses import dataclass

import numpy as np

from tools.physics.particles import ParticleSet
from tools.physics.methods.periodic_pic import deposit, gather, solve

E_CHARGE = 1.602176634e-19
E_MASS = 9.1093837139e-31
EPSILON = 8.8541878188e-12


@dataclass
class State:
    particles: ParticleSet  # x at n, vx at n-1/2
    rho: np.ndarray
    phi: np.ndarray
    electric: np.ndarray
    step: int = 0


@dataclass
class Record:
    experiment: 'Experiment'
    time: np.ndarray
    rho: np.ndarray
    phi: np.ndarray
    electric: np.ndarray
    kinetic: np.ndarray
    field_energy: np.ndarray


@dataclass(frozen=True)
class Experiment:
    length: float = 0.01
    area: float = 1.0
    density: float = 1e15
    cells: int = 64
    count: int = 8192
    displacement: float = 0.01  # k * displacement amplitude
    dt_omega: float = 0.05
    steps: int = 754

    def __post_init__(self):
        for value in (self.length, self.area, self.density, self.dt_omega):
            if not np.isfinite(value) or value <= 0:
                raise ValueError('positive finite physical and time parameters required')
        for value, minimum in ((self.cells, 4), (self.count, 1), (self.steps, 1)):
            if isinstance(value, bool) or not isinstance(value, (int, np.integer)) or value < minimum:
                raise ValueError('invalid integer simulation parameter')
        if not 0 < self.displacement < 1 or self.dt_omega >= 2:
            raise ValueError('require 0 < k*displacement < 1 and omega*dt < 2')

    @property
    def omega(self):
        return np.sqrt(self.density * E_CHARGE**2 / (EPSILON * E_MASS))

    @property
    def dt(self):
        return self.dt_omega / self.omega

    def fields(self, particles):
        rho = deposit(particles.x, -E_CHARGE * particles.weights,
                      self.length, self.cells, self.area) + E_CHARGE * self.density
        # The model is neutral by construction; discard roundoff only in solve.
        phi, electric = solve(rho, self.length, EPSILON, neutral_atol=1e-12 * E_CHARGE * self.density)
        return rho, phi, electric

    def acceleration(self, state):
        return -E_CHARGE / E_MASS * gather(state.particles.x, state.electric, self.length)

    def initialize(self):
        k = 2 * np.pi / self.length
        x0 = (np.arange(self.count) + 0.5) * self.length / self.count
        x = (x0 + self.displacement / k * np.sin(k * x0)) % self.length
        weight = self.density * self.area * self.length / self.count
        p = ParticleSet(x, np.zeros((self.count, 3)), weight)
        state = State(p, *self.fields(p))
        p.vx -= 0.5 * self.dt * self.acceleration(state)
        return state

    def advance(self, state):
        p = state.particles
        p.vx += self.dt * self.acceleration(state)
        p.x[:] = (p.x + self.dt * p.vx) % self.length
        state.rho, state.phi, state.electric = self.fields(p)
        state.step += 1

    def observe(self, state):
        p = state.particles
        vx = p.vx + 0.5 * self.dt * self.acceleration(state)
        kinetic = 0.5 * E_MASS * np.sum(p.weights * vx**2)
        edge_e = (state.phi - np.roll(state.phi, -1)) / (self.length / self.cells)
        field_energy = 0.5 * EPSILON * self.area * self.length / self.cells * np.sum(edge_e**2)
        return (state.rho.copy(), state.phi.copy(), state.electric.copy(), kinetic, field_energy)

    def run(self):
        state = self.initialize()
        frames = [self.observe(state)]
        for _ in range(self.steps):
            self.advance(state)
            frames.append(self.observe(state))
        return Record(self, np.arange(self.steps + 1) * self.dt,
                      *(np.asarray(values) for values in zip(*frames)))
