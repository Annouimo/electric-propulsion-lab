"""开放边界试算：归一化单位，右端注入，双端吸收，无磁场。"""
import math
import numpy as np

L, N, U, sigma, n0 = 1., 64, 3., 1., 1.
W = 1e-4  # 单个宏粒子代表的归一化电子数；q=-W, m=W


def source():
    # 正向入射矩：源密度分布在 u>0 的一阶矩
    p = (1 + math.erf(U / (sigma * math.sqrt(2)))) / 2
    z = math.exp(-0.5 * (U / sigma)**2) / math.sqrt(2 * math.pi)
    flux = n0 * (U*p + sigma*z)
    u = np.linspace(0, U + 8*sigma, 4097)
    g = u * np.exp(-0.5*((u-U)/sigma)**2)
    G = np.r_[0., np.cumsum((g[:-1]+g[1:])/2 * np.diff(u))]
    G /= G[-1]
    return u, G, flux, p, z


def field(x, phi_l):
    assert np.all((x >= 0) & (x <= L))
    dx = L / N
    i = np.minimum(np.floor(x/dx).astype(int), N-1)
    a = x/dx - i
    Q = np.bincount(i, weights=-W*(1-a), minlength=N+1)
    Q += np.bincount(i+1, weights=-W*a, minlength=N+1)
    width = np.full(N+1, dx)
    width[[0, -1]] *= .5
    rho = Q / width
    F = np.r_[0., np.cumsum(rho*width)]
    F += phi_l/L - np.dot((F[:-1]+F[1:])/2, width)/L
    E = np.r_[F[0], (F[1:-2]+F[2:-1])/2, F[-1]]
    Ep = (1-a)*E[i] + a*E[i+1]
    err = [abs(Q.sum()+W*len(x)), np.max(np.abs(np.diff(F)-Q)),
           abs(np.dot((F[:-1]+F[1:])/2, width)-phi_l)]
    return Ep, -rho, F, width, np.array(err)


def run(mode, dt=.001, T=5., seed=42):
    rng = np.random.default_rng(seed)
    u_grid, G, flux, p, z = source()
    # 单速试验的粒子数/步故意设为非整数；其余使用源通量。
    rate = 2250. if mode == 'mono' else flux/W
    phi_l = -4. if mode == 'pic' else 0.
    x, v = np.empty(0), np.empty((0, 3))
    remainder = 0.
    counts = np.zeros(3, dtype=np.int64)
    err = np.zeros(3)
    hist, profiles, phis, moments = [], [], [], []
    inj_mom = np.zeros(2)
    steps = round(T/dt)
    for k in range(steps):
        old = len(x)
        remainder += rate*dt
        born = int(remainder)
        remainder -= born
        x = np.r_[x, np.full(born, L)]
        v_new = rng.normal(0, sigma, (born, 3))
        v_new[:, 0] = -2. if mode == 'mono' else -np.interp(rng.random(born), G, u_grid)
        if mode == 'mono':
            v_new[:, 1:] = 0.
        inj_mom += [-v_new[:, 0].sum(), (v_new[:, 0]**2).sum()]
        v = np.concatenate((v, v_new))
        Ep, density, F, width, residual = field(x, phi_l)
        err = np.maximum(err, residual)
        if mode == 'pic':
            v[:old, 0] -= Ep[:old]*dt
            v[old:, 0] -= Ep[old:]*dt/2
        x += v[:, 0]*dt
        assert np.isfinite(x).all() and np.isfinite(v).all()
        left, right = x <= 0, x >= L
        keep = ~(left | right)
        out_l, out_r = int(left.sum()), int(right.sum())
        x, v = x[keep], v[keep]
        counts += [born, out_l, out_r]
        assert len(x) == old+born-out_l-out_r == counts[0]-counts[1]-counts[2]
        assert abs(counts[0]+remainder-rate*(k+1)*dt) < 1e-6
        if k % max(1, round(.05/dt)) == 0 or k == steps-1:
            hist.append([(k+1)*dt, len(x), *counts])
        if k >= steps//2 and k % max(1, round(.01/dt)) == 0:
            # 诊断统一采用推进、吸收之后的状态；不保留全部粒子历史。
            _, density, F, width, residual = field(x, phi_l)
            err = np.maximum(err, residual)
            profiles.append(density)
            phis.append(phi_l - np.r_[0., np.cumsum((F[:-1]+F[1:])*width/2)])
            moments.append([len(x), -v[:, 0].sum(), (v[:, 0]**2).sum()])
    hist, profiles, phis, moments = map(np.array, (hist, profiles, phis, moments))
    den, phi = profiles.mean(axis=0), phis.mean(axis=0)
    m = moments.sum(axis=0)
    inj_mean = inj_mom[0]/counts[0]
    inj_std = math.sqrt(max(0., inj_mom[1]/counts[0]-inj_mean**2))
    avg_n = m[0]/len(moments)
    mean_u = m[1]/m[0]
    std_u = math.sqrt(max(0., m[2]/m[0]-mean_u**2))
    assert np.max(err) < 1e-12
    assert np.max(np.abs(phis[:, -1])) < 1e-12
    if mode == 'mono':
        assert counts[2] == 0 and abs(avg_n-rate*L/2) <= 3
    elif mode == 'free':
        expected = n0*p
        assert counts[2] == 0 and abs(W*avg_n/L-expected) < .025
        assert np.max(np.abs(den[1:-1]-expected)) < .08
        assert abs(mean_u-(U+sigma*z/p)) < .05
        assert abs(std_u-sigma*math.sqrt(1-U/sigma*z/p-(z/p)**2)) < .05
    else:
        assert counts[1] > 0 and counts[2] > 0
    if mode != 'mono':
        expected_in = ((U**2+sigma**2)*p+U*sigma*z)/(flux/n0)
        assert abs(inj_mean-expected_in) < .02
    stats = dict(mode=mode, dt=dt, counts=counts.tolist(), remaining=len(x),
                 remainder=remainder, avg_n=avg_n, mean_u=mean_u, std_u=std_u,
                 inj_mean=inj_mean, inj_std=inj_std, mean_density=W*avg_n/L,
                 density_min=float(den[1:-1].min()), density_max=float(den[1:-1].max()),
                 phi_min=float(phi.min()), phi_max=float(phi.max()), errors=err.tolist())
    return stats, hist, den, phi


if __name__ == '__main__':
    print('NumPy', np.__version__)
    _, _, flux, p, z = source()
    print('reference:', flux, p, U+sigma*z/p, sigma*math.sqrt(1-U/sigma*z/p-(z/p)**2))
    for mode in ('mono', 'free', 'pic'):
        stats, hist, den, phi = run(mode)
        print(stats)
        print('history at integer seconds (t, alive, in, left, right):')
        print(hist[np.r_[0, np.arange(20, 100, 20), len(hist)-1]])
