from dataclasses import replace

import numpy as np

from .experiment import Experiment, E_CHARGE


def analyze(record):
    e = record.experiment
    phase = 2 * np.pi * np.arange(e.cells) / e.cells
    mode = 2 * np.mean(record.rho * np.cos(phase), axis=1) / (E_CHARGE * e.density)
    normalized = mode / mode[0]
    t = record.time * e.omega
    i = np.flatnonzero(normalized[:-1] * normalized[1:] < 0)
    zeros = t[i] - normalized[i] * (t[i+1] - t[i]) / (normalized[i+1] - normalized[i])
    if len(zeros) < 2:
        raise ValueError("at least two zero crossings are required")
    ratio = np.pi / np.mean(np.diff(zeros))
    energy = record.kinetic + record.field_energy
    return dict(omega_ratio=float(ratio),
                mode_rms=float(np.sqrt(np.mean((normalized - np.cos(t))**2))),
                max_energy_drift=float(np.max(np.abs(energy / energy[0] - 1))),
                max_charge_residual=float(np.max(np.abs(record.rho.mean(axis=1))) / (E_CHARGE * e.density)))


if __name__ == '__main__':
    base = Experiment()
    for cells, count, dt in [(32, 8192, .05), (64, 8192, .1), (64, 8192, .05), (64, 8192, .025), (128, 8192, .05), (64, 16384, .05)]:
        e = replace(base, cells=cells, count=count, dt_omega=dt, steps=round(12*np.pi/dt))
        print(cells, count, dt, analyze(e.run()))
