from dataclasses import dataclass

from tools.physics.particles.agents.particles import ParticleDistribution, ParticleSet
from tools.physics.methods.drift.drift import drift
from .agents import runner
from .agents.record import Record


@dataclass
class State:
    particles: ParticleSet
    step: int = 0


@dataclass(frozen=True)
class Experiment:
    distribution: ParticleDistribution
    count: int
    weight: float
    dt: float
    steps: int
    seed: int

    def initialize(self) -> State:
        return runner.initialize(self)

    def advance(self, state: State):
        drift(state.particles, self.dt)
        state.step += 1

    def observe(self, state: State, record: Record):
        record.add(
            state.step * self.dt,
            state.particles.x,
            state.particles.v,
        )

    def run(self) -> Record:
        return runner.run(self)
