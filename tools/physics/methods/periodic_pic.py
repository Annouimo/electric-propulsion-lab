"""Uniform periodic 1D mesh: M independent nodes on [0, length)."""
import numpy as np


def _coordinates(x, length, cells):
    u = np.remainder(x, length) / (length / cells)
    left = np.floor(u).astype(np.int64)
    return left % cells, (left + 1) % cells, u - left


def deposit(x, charges, length, cells, area):
    """CIC volume charge density (C/m³); charges has one value per particle."""
    i, j, a = _coordinates(x, length, cells)
    return (np.bincount(i, weights=charges * (1 - a), minlength=cells)
            + np.bincount(j, weights=charges * a, minlength=cells)) / (area * length / cells)


def gather(x, values, length):
    """Periodic linear interpolation of scalar nodal values."""
    i, j, a = _coordinates(x, length, len(values))
    return (1 - a) * values[i] + a * values[j]


def solve(rho, length, epsilon, *, neutral_atol=0.0):
    """Periodic finite-difference Poisson; return zero-mean phi and nodal E."""
    cells = len(rho)
    if abs(np.mean(rho)) > max(neutral_atol, 1e-12 * np.max(np.abs(rho))):
        raise ValueError("periodic Poisson requires neutral total charge")
    dx = length / cells
    eigenvalue = 4 * np.sin(np.pi * np.fft.rfftfreq(cells))**2 / dx**2
    spectrum = np.fft.rfft(rho)
    spectrum[0] = 0
    spectrum[1:] /= epsilon * eigenvalue[1:]
    phi = np.fft.irfft(spectrum, n=cells)
    electric = (np.roll(phi, 1) - np.roll(phi, -1)) / (2 * dx)
    return phi, electric
