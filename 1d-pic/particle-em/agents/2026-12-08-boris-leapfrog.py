"""Minimal prescribed-field 1D3V Boris-leapfrog experiment."""
import numpy as np


def boris(v, E, B, q_over_m, dt):
    half = q_over_m * dt / 2
    u = v + half * E
    t = half * B
    s = 2 * t / (1 + np.dot(t, t))
    u_prime = u + np.cross(u, t)
    w = u + np.cross(u_prime, s)
    return w + half * E


def run(x0, v0, E, B, dt=0.05, steps=400, q_over_m=-1.):
    # Constant fields in these verification cases.
    x = float(x0)
    v = boris(v0, E, B, q_over_m, -dt/2)
    xs = [x]
    vs = [v.copy()]
    for _ in range(steps):
        v = boris(v, E, B, q_over_m, dt)
        x += v[0] * dt
        xs.append(x)
        vs.append(v.copy())
    return np.arange(steps+1)*dt, np.array(xs), np.array(vs)


if __name__ == '__main__':
    print('NumPy', np.__version__)
    z = np.zeros(3)
    v0 = np.array([1.,0.,.3])
    E = np.array([.4,-.2,.1])
    t,x,v = run(0,v0,E,z)
    exact = t-.2*t*t
    err = np.max(np.abs(x-exact))
    print('E only final x:',x[-1], 'exact:',exact[-1], 'max x error:',err)
    assert err < 1e-10
    B = np.array([0.,0.,1.])
    t,x,v = run(0,v0,z,B)
    err = np.max(np.abs(x-np.sin(t)))
    speederr = np.max(np.abs(np.sum(v*v,axis=1)-np.dot(v0,v0)))
    print('B only max x error:',err,'speed squared error:',speederr, 'range:', x.min(),x.max())
    print('B only x samples:', list(zip(t[::20][:14].tolist(),x[::20][:14].tolist())))
    assert err < .01 and speederr < 1e-12
    # E x B drift in x: E along y, B along z.
    E = np.array([0.,1.,0.]); vd = np.array([1.,0.,.3])
    t,x,v = run(0,vd,E,B)
    err = np.max(np.abs(x-t))
    verr = np.max(np.abs(v-vd))
    print('crossed field drift final x:',x[-1],'max x error:',err,'max v error:',verr)
    assert err < 1e-10 and verr < 1e-12

# 实际执行：NumPy 2.3.5，全部断言通过。
# 纯电场：末位置 -59.999999999999375，理论 -60，最大位置误差 6.394884621840902e-13。
# 纯磁场：理论 x=sin(t)，最大位置误差 0.003926696026276079，
# 速度平方最大变化 1.3322676295501878e-15。
# 正交场平衡漂移：末位置 20.00000000000015，最大位置误差 1.4921397450962104e-13，
# 速度误差 0。
# run 返回位置时刻 t_n 对应 x_n 和半步速度 v_(n-1/2)，不应直接将两者视为同步。
# 半步初始化在初始位置冻结场，使用负半步 Boris；本次均匀静态场验证，
# 不声称验证了非均匀场、自洽 PIC、长期稳定性或严格收敛阶。
# 三个基础算例通过，建议进入研究者独立复述并整理专题，不扩展误差分析。
