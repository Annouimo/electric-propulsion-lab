"""同一空间离散、蛙跳与边界场能，比较两种取场方式。"""
import numpy as np


def run(h, method, N=64, M=4096):
    L = 2*np.pi
    dx = L/N
    q, m = -L/M, L/M
    x0 = np.arange(M)*L/M
    x = (x0 + 0.05*np.sin(x0)) % L
    v = np.zeros(M)
    history = []
    steps = round(20/h)
    for n in range(steps+1):
        s = x/dx
        i = np.floor(s).astype(int)%N
        u = s-np.floor(s)
        j = (i+1)%N
        Q = np.bincount(i, weights=q*(1-u), minlength=N)
        Q += np.bincount(j, weights=q*u, minlength=N)
        rho = Q/dx + 1
        F = np.concatenate(([0.], np.cumsum(rho*dx)))
        F -= F[:-1].mean()
        E = (F[:-1]+F[1:])/2
        if method == 'linear':
            Ep = (1-u)*E[i]+u*E[j]
        elif method == 'boundary':
            Ep = F[i+1]
        else:
            raise ValueError(method)
        a = q/m*Ep
        assert np.isclose(Q.sum(), M*q)
        assert np.isclose(F[0], F[-1])
        assert np.isclose(E.mean(), 0)
        if n == 0:
            v -= a*h/2
        v_sync = v + a*h/2
        K = 0.5*m*np.sum(v_sync**2)
        U = 0.5*dx*np.sum(F[:-1]**2)
        history.append([K+U, m*np.sum(v_sync), E[N//4]])
        if n == steps:
            break
        v += a*h
        x = (x+h*v)%L
    t = np.arange(steps+1)*h
    H, P, field = np.array(history).T
    error = 100*(H/H[0]-1)
    k = np.where((field[:-1]>0)&(field[1:]<=0))[0]
    zero = t[k] - field[k]*h/(field[k+1]-field[k])
    return t,error,P,np.diff(zero).mean()

if __name__ == '__main__':
    print('numpy', np.__version__)
    for h in (0.05,0.025,0.0125,0.00625):
        for method in ('linear','boundary'):
            t,e,P,T = run(h,method)
            print(h,method,'min/max/maxabs/final', e.min(),e.max(),np.abs(e).max(),e[-1], 'Pmax',np.abs(P).max(),'period',T)
            if h==0.0125:
                print('samples',np.round(e[:481:20],8).tolist())

# 2026-12-08 实际在容器执行上述计算（NumPy 2.3.5），八组断言通过。
# h       线性插值 maxabs H误差(%)    边界场取值 maxabs H误差(%)
# 0.05    0.22309604456738352        0.06414590889537441
# 0.025   0.1764224004137338         0.018159542551943186
# 0.0125  0.16475102517119478        0.004862329705912494
# 0.00625 0.16183260292983448        0.0012210577808424716
# h=0.0125 时最大绝对总动量：线性插值 4.35983562251079e-17，
# 边界取场 1.6886998792651444e-05；两法初始总动量均为零。
# 相同 h 下节点 E[N//4] 估计周期分别为 6.290747827660754、6.293487485370346。
# 连续时间的空间离散模型中，边界取场对应场能负梯度（节点处可能不光滑）。
# 这并非时间离散能量严格守恒；线性取场也不代表全面劣于边界取场。
# 原线性取场总力可用 CIC 权重转写为 sum(Q*E)，
# 由 Q_i=F_{i+1}-F_i-dx 和 E_i=(F_i+F_{i+1})/2、周期性、零平均场得零。
# 边界取场不具有同一抵消关系；可能引入网格自力和动量误差。
# 下一步研究能量与动量守恒的取舍。未修改原最小 PIC。
