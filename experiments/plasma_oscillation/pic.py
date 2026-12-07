"""最小一维静电 PIC：周期冷电子小扰动，无量纲单位。"""
import numpy as np

L, N, M = 2 * np.pi, 64, 4096
dx = L / N
dt, steps = 0.05, 400
q = -L / M  # 宏粒子电荷；横截面积和介电常数均取 1
m = L / M   # 宏粒子质量，q/m=-1
rho_i = 1.0  # 固定均匀离子背景

x0 = np.arange(M) * L / M
x = (x0 + 0.05 * np.sin(x0)) % L
v = np.zeros(M)

history = []
for step in range(steps + 1):
    # 1. 粒子 -> 网格：CIC 电荷分配
    s = x / dx
    i = np.floor(s).astype(int) % N
    u = s - np.floor(s)
    j = (i + 1) % N
    Q = np.bincount(i, weights=q*(1-u), minlength=N)
    Q += np.bincount(j, weights=q*u, minlength=N)
    rho = Q / dx + rho_i

    # 2. 累计积分求边界场，再得到节点场
    F = np.concatenate(([0.0], np.cumsum(rho * dx)))
    F -= F[:-1].mean()
    E = (F[:-1] + F[1:]) / 2

    # 3. 网格 -> 粒子：线性插值
    Ep = (1-u)*E[i] + u*E[j]
    a = q / m * Ep

    # 记录固定节点 x=L/4 的电场（推进前）
    history.append(E[N//4])
    assert np.isclose(Q.sum(), M*q)
    assert np.isclose(F[0], F[-1])
    assert np.isclose(E.mean(), 0)
    if step == steps:
        break

    # 4. 更新速度与位置，进入下一时间步
    v += a * dt
    x += v * dt
    x %= L

t = np.arange(steps+1)*dt
history = np.array(history)
# 用同方向过零点之间的间隔估计周期，线性插值过零时刻。
k = np.where((history[:-1] > 0) & (history[1:] <= 0))[0]
zero = t[k] - history[k]*dt/(history[k+1]-history[k])
print('downward zero crossings:', zero)
print('mean period:', np.diff(zero).mean())
print('theory period:', 2*np.pi)
print('relative period error:', np.diff(zero).mean()/(2*np.pi)-1)
print('initial field:', history[0])
print('samples:', list(zip(t[::10], history[::10])))

# 本地实际运行：向下过零时刻 [1.54752573,7.83764154,14.12779938]，
# 平均周期 6.290136825668105，冷电子小扰动理论参考 2π=6.283185307179586，
# 相对周期误差约 +0.1106%，所有运行中的断言通过。
# 仅短时单工况初步试验；尚未检查能量、时间步及网格收敛或长时稳定性。
# 用户要求连通已理解的各计算环节；初始化参数和观测方式由 AI 为试算选取。
# 不将本试算作为已审核的长期实验实现。
