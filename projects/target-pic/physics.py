"""1D3V PIC 的物理计算：电子源、CIC、静电场和 Boris 推进。"""
import math

import numpy as np
from numpy.typing import NDArray

E_CHARGE = 1.602176634e-19  # 元电荷，C；电子带负电
M_E = 9.1093837139e-31  # 电子质量，kg
EPS0 = 8.8541878188e-12  # 真空介电常数，F/m
QM = -E_CHARGE / M_E  # 固定权重电子宏粒子的荷质比，C/kg

FloatArray = NDArray[np.float64]
IndexArray = NDArray[np.intp]


def source(U: float, sigma: float) -> tuple[FloatArray, FloatArray, float]:
    """返回入射速率网格、累积分布及源高斯的正向一阶矩（m/s）。"""
    z = U / sigma
    p = (1 + math.erf(z / math.sqrt(2))) / 2
    pdf = math.exp(-z * z / 2) / math.sqrt(2 * math.pi)
    # 穿越边界的粒子按法向速率 u>0 加权，而不是直接截断高斯。
    u = np.linspace(0, U + 8 * sigma, 4097)
    g = u * np.exp(-0.5 * ((u - U) / sigma)**2)
    cdf = np.r_[0., np.cumsum((g[:-1] + g[1:]) * np.diff(u) / 2)]
    cdf /= cdf[-1]
    # CDF 用于采样；未归一化的一阶矩另用于计算实际注入通量。
    return u, cdf, U * p + sigma * pdf


def deposit(x: FloatArray, dx: float, N: int) -> tuple[FloatArray, IndexArray, FloatArray]:
    """CIC：返回节点宏粒子计数、左节点索引及右节点权重。"""
    # N 段网格有 N+1 个节点。x=L 时左节点为 N-1、右权重为 1。
    # 调用者保证 0<=x<=L，不进行周期取模。
    left = np.minimum(np.floor(x / dx).astype(np.intp), N - 1)
    fraction = x / dx - left
    count = np.bincount(left, weights=1 - fraction, minlength=N + 1)
    count += np.bincount(left + 1, weights=fraction, minlength=N + 1)
    return count, left, fraction


def field(count: FloatArray, width: FloatArray, A: float, W: float,
          phi_left: float, phi_right: float) -> tuple[FloatArray, FloatArray, FloatArray, FloatArray]:
    """返回电子数密度、电荷密度、控制体积边界场、节点场（SI）。"""
    density = W * count / (A * width)
    rho = -E_CHARGE * density  # 没有离子背景
    # 高斯定律：先由电荷密度确定电场的形状，再确定积分常数。
    face_E = np.r_[0., np.cumsum(rho * width / EPS0)]
    face_E += (
        (phi_left - phi_right) - np.dot((face_E[:-1] + face_E[1:]) / 2, width)
    ) / width.sum()
    # 内部节点取两侧边界场的均值；端点直接取物理边界场。
    node_E = np.r_[face_E[0], (face_E[1:-2] + face_E[2:-1]) / 2, face_E[-1]]
    return density, rho, face_E, node_E


def potential(face_E: FloatArray, width: FloatArray, phi_left: float) -> FloatArray:
    """由 E=-dphi/dx 积分得到控制体积边界上的电势，仅用于诊断。"""
    return phi_left - np.r_[0., np.cumsum((face_E[:-1] + face_E[1:]) * width / 2)]


def boris_z(vx: FloatArray, vy: FloatArray, Ex: FloatArray, Bz: FloatArray,
            h: float) -> tuple[FloatArray, FloatArray]:
    """Ex/Bz 几何下的 Boris 分量公式；h 为速度推进时长，vz 不变。"""
    half = QM * h / 2
    t = half * Bz
    s = 2 * t / (1 + t * t)
    # 电场半步、一次磁旋转、电场半步。两次叉乘已展开为分量公式。
    ux, uy = vx + half * Ex, vy
    wx = ux + (uy - ux * t) * s
    wy = uy - (ux + uy * t) * s
    return wx + half * Ex, wy
