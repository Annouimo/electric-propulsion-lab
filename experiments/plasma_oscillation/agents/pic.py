"""Periodic, cold, electrostatic PIC for this experiment only (SI units)."""
import numpy as np

E_CHARGE = 1.602176634e-19
M_E = 9.1093837139e-31
EPS0 = 8.8541878188e-12


class Mesh:
    def __init__(self, experiment):
        self.n0 = experiment.n0
        self.length = experiment.length
        self.cells = experiment.cells
        self.count = self.cells * experiment.particles_per_cell
        if self.cells < 3 or self.cells % 2 != 1:
            raise ValueError("Use an odd periodic grid with at least three nodes")
        if self.count <= 0 or self.length <= 0 or self.n0 <= 0:
            raise ValueError("Particle count, length and density must be positive")
        self.amplitude = experiment.amplitude
        self.dx = self.length / self.cells
        self.nodes = np.arange(self.cells) * self.dx
        self.k = 2 * np.pi * np.fft.fftfreq(self.cells, d=self.dx)
        self.k1 = 2 * np.pi / self.length
        # Each macroparticle represents n0*L/N electrons per unit area.
        self.weight_per_area = self.n0 * self.length / self.count

    def initial_positions(self):
        x0 = (np.arange(self.count) + 0.5) * self.length / self.count
        return (x0 + self.amplitude / self.k1 * np.sin(self.k1 * x0)) % self.length

    def stencil(self, x):
        u = (x % self.length) / self.dx
        i = np.floor(u).astype(np.intp)
        return i % self.cells, (i + 1) % self.cells, u - i

    def deposit(self, x):
        i, j, f = self.stencil(x)
        counts = (np.bincount(i, weights=1-f, minlength=self.cells)
                  + np.bincount(j, weights=f, minlength=self.cells))
        return counts * self.weight_per_area / self.dx

    def poisson(self, rho):
        # The periodic problem requires zero net charge. Only roundoff is removed.
        if abs(np.mean(rho)) > 1e-12 * E_CHARGE * self.n0:
            raise ValueError("Non-neutral periodic charge")
        r = np.fft.fft(rho)
        phi = np.zeros_like(r)
        phi[1:] = r[1:] / (EPS0 * self.k[1:]**2)
        field = -1j * self.k * phi
        return np.fft.ifft(phi).real, np.fft.ifft(field).real

    def solve(self, x):
        rho = E_CHARGE * (self.n0 - self.deposit(x))
        phi, field = self.poisson(rho)
        return rho, phi, field

    def gather(self, x, field):
        i, j, f = self.stencil(x)
        return (1-f) * field[i] + f * field[j]


class Record:
    def __init__(self, experiment, dt, steps):
        self.experiment = experiment
        self.time = np.arange(steps + 1) * dt
        self.nodes = np.arange(experiment.cells) * experiment.length / experiment.cells
        shape = (steps + 1, experiment.cells)
        self.rho = np.empty(shape)
        self.phi = np.empty(shape)
        self.field = np.empty(shape)
        self.kinetic = np.empty(steps + 1)
        self.electric = np.empty(steps + 1)

    def observe(self, step, v, rho, phi, field):
        self.rho[step] = rho
        self.phi[step] = phi
        self.field[step] = field
        e = self.experiment
        self.kinetic[step] = 0.5 * M_E * e.n0 * e.length * np.mean(v**2)
        self.electric[step] = 0.5 * EPS0 * e.length * np.mean(field**2)

    @property
    def mode(self):
        return 2 * np.mean(self.field * np.sin(2*np.pi*self.nodes / self.experiment.length), axis=1)
