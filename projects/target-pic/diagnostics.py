"""当前试验的数值检查、粒子收支、平均场与相空间快照。

诊断只读取粒子状态，不参与物理推进。输出保持首次试算的数据格式。
"""
import numpy as np

from physics import E_CHARGE, EPS0, FloatArray, deposit, field, potential


class Diagnostics:
    def __init__(self, config: dict, dx: float, W: float, width: FloatArray,
                 nodes: FloatArray, faces: FloatArray, steps: int):
        self.config = config
        self.dx, self.W, self.width = dx, W, width
        self.nodes, self.faces, self.steps = nodes, faces, steps
        dt, N = config['dt'], config['N']
        self.stride = max(1, round(config['sample_dt'] / dt))
        self.history_stride = max(1, round(config['history_dt'] / dt))
        self.snapshot_steps = {round(t / dt) for t in config['snapshots']}
        self.bounds = [round(t / dt) for t in config['average_bounds']]
        assert all(step % self.stride == 0 for step in self.bounds)

        # 粒子收支顺序固定为：累计注入、左端吸收、右端吸收。
        self.counts = np.zeros(3, dtype=np.int64)
        self.boundary_counts = {0: self.counts.copy()}
        self.history = [[0., 0, 0, 0, 0]]
        self.profiles, self.snapshots = [], {}
        self.errors = np.zeros(3)
        self.max_alive = 0
        self.max_dx_ratio = self.max_speed = 0.
        self.injection_moments = np.zeros(2)
        # 只累计统计窗口内的场，不保存每个时间步的全粒子状态。
        windows = len(self.bounds) - 1
        self.density_sum = np.zeros((windows, N + 1))
        self.phi_sum = np.zeros((windows, N + 2))
        self.samples = np.zeros(windows, dtype=np.int64)

    def record_injection(self, u: FloatArray) -> None:
        """累计入射速率的一阶、二阶矩，供最终统计源分布。"""
        self.injection_moments += [u.sum(), np.dot(u, u)]

    def check_field(self, count: FloatArray, rho: FloatArray, face_E: FloatArray, alive: int) -> None:
        """检查离散电荷分配、高斯定律和固定端点电势的积分约束。"""
        width = self.width
        charge_error = abs(count.sum() - alive)  # 以宏粒子数为单位
        gauss_error = np.max(np.abs(np.diff(face_E) - rho * width / EPS0))
        voltage_error = abs(
            np.dot((face_E[:-1] + face_E[1:]) / 2, width)
            - (self.config['phi_l'] - self.config['phi_r'])
        )
        self.errors = np.maximum(self.errors, [charge_error, gauss_error, voltage_error])

    def observe_velocity(self, vx: FloatArray, vy: FloatArray, vz: FloatArray) -> None:
        """记录速度和单步最大跨格比例，不将其作为强制步长门禁。"""
        if len(vx):
            self.max_dx_ratio = max(
                self.max_dx_ratio, float(np.max(np.abs(vx))) * self.config['dt'] / self.dx
            )
            self.max_speed = max(self.max_speed, float(np.sqrt(np.max(vx * vx + vy * vy + vz * vz))))

    def check_finite(self, *state: FloatArray) -> None:
        # 必须在吸收前检查，避免非有限状态被边界筛选掩盖。
        assert all(np.isfinite(a).all() for a in state)

    def record_step(self, step: int, x: FloatArray, vx: FloatArray, vy: FloatArray, vz: FloatArray,
                    born: int, out_left: int, out_right: int, rate: float, remainder: float) -> None:
        """记录吸收后的状态；平均窗口按 (lo, hi] 采样。"""
        dt = self.config['dt']
        self.counts += [born, out_left, out_right]
        assert len(x) == self.counts[0] - self.counts[1] - self.counts[2]
        assert abs(self.counts[0] + remainder - rate * step * dt) < 1e-5
        self.max_alive = max(self.max_alive, len(x))
        if step % self.history_stride == 0 or step == self.steps:
            self.history.append([step * dt, len(x), *self.counts])
        if step in self.bounds:
            self.boundary_counts[step] = self.counts.copy()
        sample = step % self.stride == 0
        snapshot = step in self.snapshot_steps
        if not (sample or snapshot):
            return
        # 重新分配吸收后的粒子，求与整数时刻位置对应的诊断场。
        count, _, _ = deposit(x, self.dx, self.config['N'])
        density, _, face_E, _ = field(
            count, self.width, self.config['A'], self.W, self.config['phi_l'], self.config['phi_r']
        )
        phi = potential(face_E, self.width, self.config['phi_l'])
        assert abs(phi[-1] - self.config['phi_r']) < 1e-9
        if sample:
            for j, (lo, hi) in enumerate(zip(self.bounds[:-1], self.bounds[1:])):
                if lo < step <= hi:
                    self.density_sum[j] += density
                    self.phi_sum[j] += phi
                    self.samples[j] += 1
            self.profiles.append([step * dt, phi.min(), phi.max(), density.max()])
        if snapshot:
            # x 在整数时刻，v 在前半步；复制以免后续推进改变快照。
            for name, a in zip(('x', 'vx', 'vy', 'vz'), (x, vx, vy, vz)):
                self.snapshots[f'{name}_{step}'] = a.copy()

    def finish(self, alive: int, rate: float, flux: float, sigma: float, remainder: float) -> tuple[dict, dict]:
        """汇总平均场、窗口对照及源统计，保留原始输出字段。"""
        assert np.all(self.samples > 0)
        assert self.errors[0] < 1e-8 and self.errors[1] < 1e-9 and self.errors[2] < 1e-9
        config, width, W = self.config, self.width, self.W
        A, dt, T = config['A'], config['dt'], config['T']
        samples, counts = self.samples, self.counts
        den_windows = self.density_sum / samples[:, None]
        phi_windows = self.phi_sum / samples[:, None]
        den_avg = self.density_sum.sum(axis=0) / samples.sum()
        phi_avg = self.phi_sum.sum(axis=0) / samples.sum()
        # 场解是线性的，由平均密度重新求得平均节点电场。
        _, _, _, E_avg = field(den_avg * A * width / W, width, A, W, config['phi_l'], config['phi_r'])
        inj_mean = self.injection_moments[0] / counts[0]
        inj_std = np.sqrt(self.injection_moments[1] / counts[0] - inj_mean**2)
        stats = dict(
            steps=self.steps, dx=self.dx, dt=dt, W=W, sigma=sigma,
            flux=flux, current_A=flux * A * E_CHARGE,
            expected_per_step=rate * dt, expected_total=rate * T,
            injected=int(counts[0]), left=int(counts[1]), right=int(counts[2]),
            remaining=alive, remainder=remainder,
            max_alive=self.max_alive, max_dx_ratio=self.max_dx_ratio, max_speed=self.max_speed,
            max_charge_count_error=float(self.errors[0]),
            max_gauss_residual_V_m=float(self.errors[1]),
            max_voltage_error_V=float(self.errors[2]),
            injected_mean_u=float(inj_mean), injected_std_u=float(inj_std),
            samples=samples.tolist(),
            window_flows=[
                (self.boundary_counts[hi] - self.boundary_counts[lo]).tolist()
                for lo, hi in zip(self.bounds[:-1], self.bounds[1:])
            ],
            window_mean_alive=(den_windows @ width * A / W).tolist(),
            average_alive=float(den_avg @ width * A / W),
            phi_min=float(phi_avg.min()), phi_min_x=float(self.faces[phi_avg.argmin()]),
            density_max=float(den_avg.max()), density_max_x=float(self.nodes[den_avg.argmax()]),
            density_min=float(den_avg.min()),
            phi_window_maxdiff=float(np.max(np.abs(phi_windows[-1] - phi_windows[0]))),
            density_window_rel_l1=float(
                np.dot(np.abs(den_windows[-1] - den_windows[0]), width) / np.dot(den_avg, width)
            ),
        )
        arrays = dict(
            nodes=self.nodes, faces=self.faces, width=width,
            den_avg=den_avg, phi_avg=phi_avg, E_avg=E_avg,
            den_windows=den_windows, phi_windows=phi_windows,
            history=np.asarray(self.history), profiles=np.asarray(self.profiles), **self.snapshots,
        )
        return stats, arrays
