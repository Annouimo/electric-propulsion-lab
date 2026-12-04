import numpy as np

from tools.physics.particles.agents.particles import Particles
from tools.physics.drift.drift import drift

rng = np.random.default_rng(42)

N = 10_000
dt = 1e-9  # s
steps = 30

p = Particles(
    x=rng.normal(0, 1e-3, size=N),  # m
    v=rng.normal(0, 1e5, size=(N, 3)),  # m/s
    weight=1,
)

for _ in range(steps):
    drift(p, dt)
