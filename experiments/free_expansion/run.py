from experiments.free_expansion.experiment import Experiment
from tools.physics.particles.agents.particles import ParticleDistribution


if __name__ == "__main__":
    experiment = Experiment(
        distribution=ParticleDistribution.gaussian(
            x_mean=0, x_std=1e-3,  # m
            v_mean=0, v_std=1e5,  # m/s
        ),
        count=10_000,
        weight=1,
        dt=1e-9,  # s
        steps=30,
        seed=42,
    )
    record = experiment.run()
