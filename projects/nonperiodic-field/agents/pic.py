"""有限空间静电 PIC：固定电势、端点半控制体积、CIC + 蛙跳。"""
import numpy as np


def field(x, q, N, L, phi_l, phi_r, rho_i=0., eps0=1.):
    dx = L / N
    assert np.all((0 <= x) & (x < L))  # 本专题不处理粒子流出
    s = x / dx
    i = np.minimum(np.floor(s).astype(int), N-1)
    u = s - i
    Q = np.bincount(i, weights=q*(1-u), minlength=N+1)
    Q += np.bincount(i+1, weights=q*u, minlength=N+1)
    width = np.full(N+1, dx)
    width[[0, -1]] *= 0.5
    rho = Q / width + rho_i
    F = np.r_[0., np.cumsum(rho * width / eps0)]
    F += (phi_l-phi_r)/L - np.dot((F[:-1]+F[1:])/2, width)/L
    E = np.r_[F[0], (F[1:-2]+F[2:-1])/2, F[-1]]
    Ep = (1-u)*E[i] + u*E[i+1]
    return Ep, Q, rho, F, width


def potential(F, width, phi_l):
    # 仅在需要输出时计算；坐标为控制体积边界。
    return phi_l - np.r_[0., np.cumsum((F[:-1]+F[1:])*width/2)]


def run(N=64, dt=0.025, M=4096):
    L, T = 1., 12.
    phi_l, phi_r = 0., 0.03
    W = 0.4  # 电子总电荷 -W；固定离子密度 +1
    q, m = -W/M, W/M
    s = (np.arange(M)+0.5)*W/M-W/2
    x = 0.52 + 0.7*s
    v = np.zeros(M)
    t = np.arange(round(T/dt)+1)*dt
    history = []
    err_q = err_gauss = err_voltage = err_x = 0.
    first_cross = None
    xmin, xmax = 1., 0.
    for n, time in enumerate(t):
        Ep, Q, rho, F, width = field(x, q, N, L, phi_l, phi_r, rho_i=1.)
        a = q/m*Ep
        err_q = max(err_q, abs(Q.sum()-M*q))
        err_gauss = max(err_gauss, np.max(np.abs(np.diff(F)-rho*width)))
        err_voltage = max(err_voltage, abs(np.dot((F[:-1]+F[1:])/2, width)-(phi_l-phi_r)))
        # 连续冷电子薄层解析解：质心平移和厚度振荡。
        center = 0.55 - 0.03*np.cos(np.sqrt(1-W)*time)
        scale = 1 - 0.3*np.cos(time)
        exact = center + scale*s
        err_x = max(err_x, np.max(np.abs(x-exact)))
        xmin, xmax = min(xmin, x.min()), max(xmax, x.max())
        if first_cross is None and np.any(np.diff(x) <= 0):
            first_cross = float(time)
        history.append([time, x.mean(), (x.max()-x.min())/2, center, scale*(s[-1]-s[0])/2])
        if n == len(t)-1:
            break
        if n == 0:
            v -= a*dt/2
        v += a*dt
        x += v*dt
    phi = potential(F, width, phi_l)
    assert err_q < 1e-12 and err_gauss < 1e-12 and err_voltage < 1e-12
    assert abs(phi[-1]-phi_r) < 1e-12
    history = np.array(history)
    err_center = np.max(np.abs(history[:,1]-history[:,3]))
    err_width = np.max(np.abs(history[:,2]-history[:,4]))
    assert err_center < 1e-4 and err_width < 0.02
    return history, dict(N=N, dt=dt, charge=err_q, gauss=err_gauss,
        voltage=err_voltage, position=err_x, center=err_center, halfwidth=err_width,
        xmin=xmin, xmax=xmax,
        first_cross=first_cross, phi_right=phi[-1], final_center=x.mean(), final_halfwidth=(x.max()-x.min())/2)


if __name__ == '__main__':
    print('NumPy', np.__version__)
    for N in (64, 128):
        history, stats = run(N)
        print(stats)
        if N == 64:
            print('samples [t, center, halfwidth, exact center, exact halfwidth]')
            print(history[::40])
    # 单独覆盖端点 CIC（动态薄层不靠近壁面）。
    Ep, Q, rho, F, width = field(np.array([.05,.44,.93]), -1., 4, 1., 0., 1.)
    print('endpoint Q', Q, 'F', F)
    assert np.allclose(Q, [-.8,-.44,-.76,-.28,-.72])
    assert np.isclose(Q.sum(), -3) and np.isclose(potential(F,width,0.)[-1], 1.)
