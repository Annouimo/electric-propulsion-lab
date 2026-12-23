"""最小 1D3V 静电 PIC：右端注入、两端吸收、局部 z 向磁场。"""
import argparse
import json
import math
from pathlib import Path

import numpy as np

from diagnostics import Diagnostics
from physics import E_CHARGE, M_E, boris_z, deposit, field, source


def run(config: dict) -> tuple[dict, dict]:
    """从空域启动；输入沿用 JSON 配置，返回统计结果与诊断数组。"""
    # 物理参数使用 SI；温度以 eV 给出。N 是网格段数。
    L, A, N = config['L'], config['A'], config['N']
    dt, T = config['dt'], config['T']
    phi_left, phi_right = config['phi_l'], config['phi_r']
    B, b0, b1 = config['B'], config['b0'], config['b1']
    dx = L / N
    W = config['n0'] * A * dx / config['ppc']  # 一个宏粒子代表的电子数
    sigma = math.sqrt(config['temperature_eV'] * E_CHARGE / M_E)
    u_grid, cdf, moment = source(config['U'], sigma)
    flux = config['n0'] * moment  # 入射电子数/(m²·s)
    rate = flux * A / W  # 宏粒子数/s
    steps = round(T / dt)
    assert math.isclose(steps * dt, T, rel_tol=1e-12)

    # 非周期网格：端点控制体积的宽度为 dx/2。
    width = np.full(N + 1, dx)
    width[[0, -1]] *= 0.5
    nodes = np.linspace(0, L, N + 1)
    faces = np.r_[0., np.cumsum(width)]
    diagnostics = Diagnostics(config, dx, W, width, nodes, faces, steps)
    rng = np.random.default_rng(config['seed'])
    x, vx, vy, vz = [np.empty(0) for _ in range(4)]
    remainder = 0.

    for k in range(steps):
        # 旧粒子位置在 t=k*dt，速度在 t-dt/2。
        old = len(x)

        # 1. 右端分批注入；新粒子在 t 出生，速度与位置同步。
        remainder += rate * dt
        born = int(remainder)
        remainder -= born
        if born:
            # 法向速度逆 CDF 采样，切向速度仍是独立高斯。
            u = np.interp(rng.random(born), cdf, u_grid)
            tangential = rng.normal(0, sigma, (born, 2))
            diagnostics.record_injection(u)
            # 简单数组拼接，不建立预分配粒子池。
            x = np.concatenate((x, np.full(born, L)))
            vx = np.concatenate((vx, -u))
            vy = np.concatenate((vy, tangential[:, 0]))
            vz = np.concatenate((vz, tangential[:, 1]))

        # 2. 新旧粒子共同参与 CIC 分配与固定电势的自洽求场。
        count, left, fraction = deposit(x, dx, N)
        _, rho, face_E, node_E = field(count, width, A, W, phi_left, phi_right)
        diagnostics.check_field(count, rho, face_E, len(x))

        # 3. 电场回插值复用 CIC 权重；磁场直接按当前位置取值。
        Ex = (1 - fraction) * node_E[left] + fraction * node_E[left + 1]
        Bz = B * ((x >= b0) & (x <= b1))
        # 旧粒子整步、新粒子半步，统一进入 t+dt/2 速度时间层。
        vx[:old], vy[:old] = boris_z(vx[:old], vy[:old], Ex[:old], Bz[:old], dt)
        vx[old:], vy[old:] = boris_z(vx[old:], vy[old:], Ex[old:], Bz[old:], dt / 2)
        diagnostics.observe_velocity(vx, vy, vz)

        # 4. 统一推进位置至 t+dt，随后吸收越界粒子。
        x += vx * dt
        diagnostics.check_finite(x, vx, vy, vz)
        left, right = x <= 0, x >= L
        keep = ~(left | right)
        out_left, out_right = np.count_nonzero(left), np.count_nonzero(right)
        # 同一布尔数组筛选全部属性；不反射，不做步内碰壁定位。
        x, vx, vy, vz = x[keep], vx[keep], vy[keep], vz[keep]

        # 5. 诊断读取吸收之后、下一次注入之前的状态，不干预推进。
        diagnostics.record_step(k + 1, x, vx, vy, vz, born, out_left, out_right, rate, remainder)

    return diagnostics.finish(len(x), rate, flux, sigma, remainder)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('config', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    stats, arrays = run(json.loads(args.config.read_text()))
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'stats.json').write_text(json.dumps(stats, indent=2) + '\n')
    np.savez_compressed(args.output / 'diagnostics.npz', **arrays)
    print(json.dumps(stats, indent=2))


if __name__ == '__main__':
    main()
