"""一维周期 CIC、累计积分求场与线性插值。无量纲示例 A=eps0=1。

研究者认识到双线性分配并非按欧氏距离分配，而是两个方向的线性权重相乘。
本例选择节点中心控制体积，先求边界场、再平均为节点场，沿用相同 CIC 权重插值。
这是局部试验选择，不是长期网格布局定案。
"""
import numpy as np

L, N = 4.0, 4
dx = L / N
q = -1.0  # 每个电子宏粒子的电荷


def solve(x):
    # rho 和 E 位于 x=i*dx；rho_i 对应以该节点为中心的控制体积。
    s = (x % L) / dx
    i = np.floor(s).astype(int)
    u = s - i
    j = (i + 1) % N

    Q = np.bincount(i, weights=q * (1-u), minlength=N)
    Q += np.bincount(j, weights=q*u, minlength=N)
    rho = Q / dx - len(x)*q / L  # 加入均匀中和离子背景

    # F[k] 位于 (k-0.5)*dx；跨过节点控制体积后到下一个边界。
    F = np.concatenate(([0.0], np.cumsum(rho*dx)))
    F -= F[:-1].mean()
    E = (F[:-1] + F[1:]) / 2  # 左右边界平均，得到节点电场
    Ep = (1-u)*E[i] + u*E[j]  # 插值回粒子位置

    assert np.isclose(Q.sum(), len(x)*q)
    assert np.isclose(F[-1], F[0])
    assert np.isclose(E.mean(), 0)
    assert np.allclose(np.diff(F)/dx, rho)
    return Q, rho, E, Ep


if __name__ == '__main__':
    x = np.array([0.2, 0.7, 1.3, 2.1, 2.4, 2.8, 3.2, 3.7])
    Q, rho, E, Ep = solve(x)
    for name, value in [('Q', Q), ('rho', rho), ('E', E), ('Ep', Ep)]:
        print(name, np.round(value, 6))
    assert np.allclose(solve(np.arange(N)*dx)[2], 0)
    assert np.allclose(solve(x + L)[3], Ep)
    assert np.isclose(q * Ep.sum(), 0)
    # 检验跨过节点（含周期边界）时沉积连续。
    for p in (0., 1., 2., 3.):
        assert np.allclose(solve(np.array([p-1e-8]))[0], solve(np.array([p+1e-8]))[0], atol=3e-8)
    print('checks passed')

# 本地实际运行：Q=[-2,-1.6,-2,-2.4]，rho=[0,0.4,0,-0.4]，
# E=[-0.2,0,0.2,0]，Ep=[-0.16,-0.06,0.06,0.18,0.12,0.04,-0.04,-0.14]。
# 所有示例断言通过；未验证动态推进、能量误差及收敛性。
