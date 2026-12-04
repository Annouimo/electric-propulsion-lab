import numpy as np

from tools.physics.particles.agents.particles import ParticleDistribution, ParticleSet
from tools.physics.methods.drift.drift import drift

rng = np.random.default_rng(42)

N = 10_000
dt = 1e-9  # s
steps = 30

distribution = ParticleDistribution.gaussian(
    x_mean=0, x_std=1e-3,  # m
    v_mean=0, v_std=1e5,  # m/s
)
p = ParticleSet.from_distribution(distribution, N, weight=1, rng=rng)

for _ in range(steps):
    drift(p, dt)
