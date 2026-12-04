"""Run the baseline and one-factor refinements; write reproducible evidence."""
from dataclasses import replace
import json
from pathlib import Path

import numpy as np

from ..experiment import Experiment
from .pic import E_CHARGE


def summarize(r):
    e = r.experiment
    tau = r.time * e.omega_pe / (2*np.pi)
    y = r.mode / r.mode[0]
    i = np.flatnonzero((y[:-1] < 0) & (y[1:] >= 0))
    crossings = tau[i] - y[i] * (tau[i+1]-tau[i]) / (y[i+1]-y[i])
    frequency = 1 / np.mean(np.diff(crossings))
    energy = r.kinetic + r.electric
    return {
        "omega_over_theory": float(frequency),
        "frequency_error_percent": float(100*(frequency-1)),
        "mode_rms_error": float(np.sqrt(np.mean((y-np.cos(2*np.pi*tau))**2))),
        "max_energy_error_percent": float(100*np.max(np.abs(energy/energy[0]-1))),
        "max_charge_residual": float(np.max(np.abs(np.mean(r.rho, axis=1)))/(E_CHARGE*e.n0)),
        "initial_mode_V_per_m": float(r.mode[0]),
    }


def svg(r):
    # Show the first four theoretical periods, using the actual signed mode.
    tau = r.time * r.experiment.omega_pe / (2*np.pi)
    keep = tau <= 4 + 1e-10
    t = tau[keep][::8]
    y = (r.mode[keep] / r.mode[0])[::8]
    def points(values):
        return " ".join(f"{56+150*a:.2f},{150-100*b:.2f}" for a,b in zip(t,values))
    ticks = "".join(f'<path d="M{56+150*i} 45 V255" stroke="#d7dce4"/><text x="{56+150*i}" y="277" text-anchor="middle">{i}</text>' for i in range(5))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 310" role="img" aria-label="Measured electric field mode versus cold plasma theory">
<rect width="700" height="310" fill="white" rx="8"/>
<g font-family="sans-serif" font-size="13" fill="#263348">
<text x="56" y="23" font-size="17" font-weight="bold">Electric field mode: PIC vs cold-plasma theory</text>
{ticks}<path d="M56 50 H656 M56 150 H656 M56 250 H656" stroke="#d7dce4"/>
<text x="46" y="55" text-anchor="end">1</text><text x="46" y="155" text-anchor="end">0</text><text x="46" y="255" text-anchor="end">-1</text>
<text x="356" y="299" text-anchor="middle">Time / theoretical period</text>
<text x="12" y="35">E₁ / E₁(0)</text>
<polyline points="{points(np.cos(2*np.pi*t))}" fill="none" stroke="#888" stroke-width="2" stroke-dasharray="5 4"/>
<polyline points="{points(y)}" fill="none" stroke="#1267b1" stroke-width="1.6"/>
<path d="M470 35 h22" stroke="#1267b1" stroke-width="2"/><text x="498" y="39">PIC</text>
<path d="M550 35 h22" stroke="#888" stroke-dasharray="5 4"/><text x="578" y="39">Theory</text>
</g></svg>\n'''


def main():
    e = Experiment()
    r = e.run()
    cases = {
        "baseline": r,
        "time_coarse": replace(e, steps_per_period=64).run(),
        "time_fine": replace(e, steps_per_period=256).run(),
        "grid_coarse": replace(e, cells=31, particles_per_cell=128).run(),
        "grid_fine": replace(e, cells=127, particles_per_cell=32).run(),
        "particles_coarse": replace(e, particles_per_cell=16).run(),
        "particles_fine": replace(e, particles_per_cell=128).run(),
        "long_run": replace(e, periods=12).run(),
    }
    summary = {name: summarize(record) for name, record in cases.items()}
    out = Path(__file__).parent
    (out / "results.json").write_text(json.dumps(summary, indent=2)+"\n", encoding="utf-8")
    (out / "oscillation.svg").write_text(svg(r), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
