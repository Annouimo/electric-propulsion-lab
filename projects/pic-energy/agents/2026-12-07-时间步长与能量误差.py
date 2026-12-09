"""固定空间网格、粒子与初始条件，只改变时间步长。
沿用首次能量诊断的边界场能量定义。总模拟时间固定为 20。
"""
import numpy as np

def run(dt):
    L, N, M = 2*np.pi, 64, 4096
    dx = L/N
    steps = round(20/dt)
    q, m = -L/M, L/M
    x0 = np.arange(M)*L/M
    x = (x0+0.05*np.sin(x0)) % L
    v = np.zeros(M)
    history = []
    for step in range(steps+1):
        s = x/dx
        i = np.floor(s).astype(int)%N
        u = s-np.floor(s)
        j = (i+1)%N
        Q = np.bincount(i, weights=q*(1-u), minlength=N)
        Q += np.bincount(j, weights=q*u, minlength=N)
        rho = Q/dx + 1.0
        F = np.concatenate(([0.0], np.cumsum(rho*dx)))
        F -= F[:-1].mean()
        E = (F[:-1]+F[1:])/2
        Ep = (1-u)*E[i]+u*E[j]
        a = q/m*Ep
        K = np.sum(0.5*m*v**2)
        U = 0.5*np.sum(F[:-1]**2)*dx
        H = K+U
        history.append(H)
        assert np.isclose(Q.sum(), M*q)
        assert np.isclose(F[0], F[-1])
        assert np.isclose(E.mean(), 0)
        if step == steps: break
        v += a*dt
        x += v*dt
        x %= L
    t = np.arange(steps+1)*dt
    H = np.array(history)
    return t, H

if __name__ == '__main__':
    print('numpy',np.__version__)
    for dt in (0.05,0.025,0.0125):
        t,H=run(dt)
        err=(H/H[0]-1)*100
        print('dt',dt,'steps',len(t)-1,'initial', H[0], 'min,max,maxabs,final', err.min(),err.max(), np.max(np.abs(err)), err[-1])
        print('samples',np.round(err[:round(6/dt)+1:round(.25/dt)],4).tolist())

# 本轮实际运行环境 NumPy 2.3.5，所有断言通过。
# dt       steps   min (%)      max (%)      maxabs (%)   final (%)
# 0.05      400    -2.51557012   2.48050923   2.51557012  -1.96108711
# 0.025     800    -1.31502847   1.18652619   1.31502847  -1.07322691
# 0.0125   1600    -0.70558720   0.55399507   0.70558720  -0.60826743
# 初始总能量均为 0.0039238310849385154。
# 减半 dt 后误差幅度大致减半，表明时间离散误差显著。
# 尚不能判定严格收敛阶或排除空间离散与能量诊断误差。
# 后续可用简谐振子理解先更新速度再更新位置带来的能量误差。
