"""沿用最小 PIC 的全部物理计算，仅增加能量诊断。
采用归一化单位 A=eps0=1；暂取不重复的边界场 F[:-1] 的平方和估计电场能。
节点场 E 与边界场 F 的诊断差异、离散能量一致性尚待研究。
"""
import numpy as np

L, N, M = 2 * np.pi, 64, 4096
dx = L / N
dt, steps = 0.05, 400
q, m = -L / M, L / M
rho_i = 1.0
x0 = np.arange(M) * L / M
x = (x0 + 0.05 * np.sin(x0)) % L
v = np.zeros(M)

history = []
for step in range(steps + 1):
    s = x / dx
    i = np.floor(s).astype(int) % N
    u = s - np.floor(s)
    j = (i + 1) % N
    Q = np.bincount(i, weights=q*(1-u), minlength=N)
    Q += np.bincount(j, weights=q*u, minlength=N)
    rho = Q / dx + rho_i

    F = np.concatenate(([0.0], np.cumsum(rho * dx)))
    F -= F[:-1].mean()
    E = (F[:-1] + F[1:]) / 2
    Ep = (1-u)*E[i] + u*E[j]
    a = q / m * Ep

    # 观测同一时间层的位置与速度，使用 N 个不重复的边界场
    K = np.sum(0.5 * m * v**2)
    U = 0.5 * np.sum(F[:-1]**2) * dx
    H = K + U
    history.append([K, U, H])
    assert np.isclose(Q.sum(), M*q)
    assert np.isclose(F[0], F[-1])
    assert np.isclose(E.mean(), 0)
    if step == steps:
        break

    v += a * dt
    x += v * dt
    x %= L

t = np.arange(steps + 1) * dt
history = np.array(history)
K, U, H = history.T
relative_error = H / H[0] - 1
print('initial energy:', H[0])
print('relative energy error min/max:', relative_error.min(), relative_error.max())
print('final error:', relative_error[-1])
print('samples (t, K/H0, U/H0, H/H0):')
for ti, row in zip(t[::10], history[::10] / H[0]):
    print(f'{ti:.1f}', *[f'{x:.6f}' for x in row])

# 本轮在本地实际执行上述计算，所有断言通过。
# 初始总能量 0.0039238310849385154。
# 401 个时刻，t=0 至 20，总能量相对初值的误差范围：
# -0.02515570119937982 至 +0.024805092331295908；
# 末时刻误差 -0.019610871144178255。
# 观察到动能和电场能交换、总能量有周期性起伏。
# 不据此断定误差来源，也不能据短时试算断言长期稳定。
# 下一步控制变量，缩小 dt 并保持总模拟时长不变。
