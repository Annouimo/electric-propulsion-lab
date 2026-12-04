import math
import operator

import numpy as np

from tools.physics.particles.agents.particles import ParticleSet
from .record import Record


def initialize(experiment):
    from ..experiment import State

    rng = np.random.default_rng(experiment.seed)
    particles = ParticleSet.from_distribution(
        experiment.distribution,
        experiment.count,
        experiment.weight,
        rng=rng,
    )
    return State(particles)


def run(experiment):
    if isinstance(experiment.steps, (bool, np.bool_)):
        raise TypeError("steps must be an integer")
    steps = operator.index(experiment.steps)
    if steps < 0:
        raise ValueError("steps must be nonnegative")
    if not math.isfinite(experiment.dt) or experiment.dt <= 0:
        raise ValueError("dt must be positive and finite")

    state = experiment.initialize()
    record = Record(experiment)
    experiment.observe(state, record)

    for _ in range(steps):
        experiment.advance(state)
        experiment.observe(state, record)

    return record
