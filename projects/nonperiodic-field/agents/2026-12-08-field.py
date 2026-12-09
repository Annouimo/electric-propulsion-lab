"""给定单元常值电荷密度，求边界电场及电势。"""
import numpy as np


def solve_field(rho, dx, phi_l, phi_r, eps0=1.0):
    L = len(rho) * dx
    G = np.concatenate(([0.0], np.cumsum(rho * dx / eps0)))
    G_mean = ((G[:-1] + G[1:]) / 2).mean()
    E = G - G_mean + (phi_l - phi_r) / L
    phi = phi_l - np.concatenate(([0.0], np.cumsum((E[:-1] + E[1:]) * dx / 2)))
    return E, phi


if __name__ == '__main__':
    N, L = 100, 1.0
    dx = L / N
    x = np.linspace(0, L, N+1)
    cases = [
        ('vacuum', np.zeros(N), 0., 1., -np.ones_like(x), x),
        ('uniform positive charge', np.ones(N), 0., 0., x-.5, x*(1-x)/2),
    ]
    for name, rho, pl, pr, ex, ph in cases:
        E, phi = solve_field(rho, dx, pl, pr)
        errE = np.max(np.abs(E-ex))
        errphi = np.max(np.abs(phi-ph))
        residual = np.max(np.abs(np.diff(E)/dx-rho))
        print(name, 'max E error',errE,'max phi error',errphi,'Gauss residual',residual,'end potentials',phi[0],phi[-1],'mid potential',phi[N//2])
        assert errE < 1e-12 and errphi < 1e-12 and residual < 1e-12
        assert np.isclose(phi[0],pl) and np.isclose(phi[-1],pr)
    print('numpy',np.__version__)

# 2026-12-08 本轮实际在容器执行上述脚本，NumPy 2.3.5，断言通过。
# 真空：E 最大误差 0；phi 最大误差 6.661338147750939e-16。
# 均匀正电荷：E 最大误差 3.3306690738754696e-16；
# phi 最大误差 1.249000902703301e-16；高斯残差 4.6629367034256575e-15。
# 此时 phi(0.5)=0.1250000000000001；phi(L)=1.734723475976807e-17。
# rho 为 N 个单元的分段常值密度，E 和 phi 为 N+1 个边界值。
# 单元内 E 线性，梯形积分精确计算该离散模型的电势差（浮点误差除外）。
# 尚未接入粒子电荷分配或边界处理；不能直接照搬周期网格的取模。
