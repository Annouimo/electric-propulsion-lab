"""最简单的粒子电荷统计与一维求场示例。

无量纲演示：L=4，A=1，eps0=1，每个电子宏粒子电荷为 -1。
固定均匀正离子背景中和总电子电荷。周期电势，平均电场为零。
"""
import numpy as np

L, N = 4, 4
dx = L / N
x = np.array([0.2, 0.7, 1.3, 2.1, 2.4, 2.8, 3.2, 3.7])
counts, edges = np.histogram(x % L, bins=N, range=(0, L))
rho_e = -counts / dx
rho_i = len(x) / L
rho = rho_e + rho_i

E = np.concatenate(([0.0], np.cumsum(rho * dx)))
E -= np.mean(E[:-1])

print("counts:", counts)
print("edges:", edges)
print("rho:", rho)
print("E:", E)
assert counts.sum() == len(x)
assert np.allclose(np.diff(E) / dx, rho)
assert np.isclose(E[0], E[-1])
assert np.isclose(E[:-1].mean(), 0)

# 对话中的示例已在本地 NumPy 运行验证：
# counts = [2, 1, 3, 2]
# rho = [0, 1, -1, 0]
# E = [-0.25, -0.25, 0.75, -0.25, -0.25]
# 仅验证统计与求场的衔接，不包含粒子推进。
# 直接分区统计的局限：粒子在格内移动时密度不变，跨格时密度突变。
