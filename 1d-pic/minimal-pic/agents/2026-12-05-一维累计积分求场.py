"""一维周期静电求场：用累计积分验证余弦电荷分布。

采用无量纲示例 L=2π、eps0=1、rho(x)=cos(x)，解析电场为 sin(x)。
这里只验证求场，不包含粒子沉积或推进。
"""
import numpy as np

for N in (16, 32, 64, 100, 128):
    dx = 2 * np.pi / N
    x = (np.arange(N) + 0.5) * dx  # arange: 网格编号；逐元素运算得到中点
    rho = np.cos(x)                # 对整个数组逐元素求余弦

    # 每格电荷密度乘 dx，累计积分；拼接起始点，共 N+1 个边界。
    E = np.concatenate(([0.0], np.cumsum(rho * dx)))
    E -= np.mean(E[:-1])           # 周期电势要求平均电场为零；不重复计算终点

    exact = np.sin(np.arange(N + 1) * dx)
    error = np.max(np.abs(E - exact))
    print(f"N={N:3d}, max_error={error:.8e}")
    assert np.isclose(E[-1], E[0], atol=1e-12)
    assert np.isclose(np.mean(E[:-1]), 0, atol=1e-12)
