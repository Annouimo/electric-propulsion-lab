from tools.physics.particles.agents.particles import ParticleSet


def drift(p: ParticleSet, dt: float) -> None:
    """无场、无碰撞、无边界作用的自由漂移；dt 为有限的时间间隔（s）。"""
    p.x += p.vx * dt
