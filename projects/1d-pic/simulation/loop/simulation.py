from simulation.configuration.config import Config
from particles.state.particles import Particles
from diagnostics.recording.recorder import Recorder


class Simulation:
    """Free drift only; not a self-consistent PIC simulation."""

    def __init__(self, particles, dt, recorder):
        self.particles = particles
        self.dt = dt
        self.recorder = recorder
        self.step_index = 0
        self.record()

    @property
    def time(self):
        return self.step_index * self.dt

    def record(self):
        p = self.particles
        self.recorder.record(self.time, p.x, p.v, p.weights)

    # @label simulation-step
    def step(self):
        self.particles.advance(self.dt)
        self.step_index += 1
        self.record()

    def run(self, n_steps):
        if n_steps < 0:
            raise ValueError("negative step count")
        for _ in range(n_steps):
            self.step()


def initialize(config: Config):
    n_steps = config.resolve_steps()
    particles = Particles(config.x, config.v, config.weight)
    return Simulation(particles, config.dt, Recorder()), n_steps
