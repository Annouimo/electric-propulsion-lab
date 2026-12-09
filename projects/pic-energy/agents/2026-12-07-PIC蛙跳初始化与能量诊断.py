"""保持最小 PIC 空间计算不变，对比辛欧拉和蛙跳。
蛙跳初始化 v(-h/2)=v(0)-a(0)h/2；循环中保留原 kick-drift。
观测时用 v_sync=v+a*h/2 同步到位置时间层。
"""
import numpy as np

def run(h, method):
    L, N, M = 2*np.pi, 64, 4096
    dx = L/N
    q, m = -L/M, L/M
    x0 = np.arange(M)*L/M
    x = (x0+0.05*np.sin(x0)) % L
    v = np.zeros(M)
    H = []
    steps = round(20/h)
    for n in range(steps+1):
        s = x/dx
        i = np.floor(s).astype(int)%N
        u = s-np.floor(s)
        j = (i+1)%N
        Q = np.bincount(i, weights=q*(1-u), minlength=N)
        Q += np.bincount(j, weights=q*u, minlength=N)
        rho = Q/dx+1
        F = np.concatenate(([0.], np.cumsum(rho*dx)))
        F -= F[:-1].mean()
        E = (F[:-1]+F[1:])/2
        a = q/m*((1-u)*E[i]+u*E[j])
        assert np.isclose(Q.sum(), M*q)
        assert np.isclose(F[0], F[-1])
        assert np.isclose(E.mean(), 0)

        if method == "leapfrog" and n == 0:
            v -= a*h/2
        v_sync = v+a*h/2 if method == "leapfrog" else v
        H.append(0.5*m*np.sum(v_sync**2)+0.5*dx*np.sum(F[:-1]**2))
        if n == steps:
            break
        v += a*h
        x = (x+h*v)%L
    H = np.array(H)
    return 100*(H/H[0]-1)

if __name__ == "__main__":
    for h in (0.05, 0.025, 0.0125):
        for method in ("euler", "leapfrog"):
            err = run(h, method)
            print(h, method, err.min(), err.max(), np.max(np.abs(err)), err[-1])
            print(np.round(err[:round(6/h)+1:round(0.5/h)], 6))

# 本轮实际使用 NumPy 2.3.5 运行相同计算核心，所有原有断言通过。
# h       辛欧拉 maxabs (%)    蛙跳 maxabs (%)
# 0.05    2.515570119938       0.223096044567
# 0.025   1.315028465347       0.176422400414
# 0.0125  0.705587198273       0.164751025171
# 蛙跳显著降低能量波动，但 dt 减半时不再呈四倍减小。
# 固定空间网格、粒子数、初始条件、总时长 20。
# 剩余误差可能来自空间离散或场能与力的离散不一致，尚未定位。
# 本轮不修改原 minimal-pic/pic.py。
