"""Minimal electrostatic 1D3V PIC in SI units; right injection, absorbing ends."""
import argparse
import json
import math
from pathlib import Path
import numpy as np

E_CHARGE = 1.602176634e-19
M_E = 9.1093837139e-31
EPS0 = 8.8541878188e-12
QM = -E_CHARGE / M_E


def source(U, sigma):
    z = U/sigma
    p = (1+math.erf(z/math.sqrt(2)))/2
    pdf = math.exp(-z*z/2)/math.sqrt(2*math.pi)
    u = np.linspace(0,U+8*sigma,4097)
    g = u*np.exp(-0.5*((u-U)/sigma)**2)
    G = np.r_[0.,np.cumsum((g[:-1]+g[1:])*np.diff(u)/2)]
    G /= G[-1]
    return u,G,U*p+sigma*pdf


def deposit(x,dx,N):
    # CIC includes the physical endpoints, without periodic wrapping.
    i = np.minimum(np.floor(x/dx).astype(np.intp),N-1)
    a = x/dx-i
    count = np.bincount(i,weights=1-a,minlength=N+1)
    count += np.bincount(i+1,weights=a,minlength=N+1)
    return count,i,a


def field(count,width,A,W,pl,pr):
    density = W*count/(A*width)
    rho = -E_CHARGE*density
    F = np.r_[0.,np.cumsum(rho*width/EPS0)]
    F += ((pl-pr)-np.dot((F[:-1]+F[1:])/2,width))/width.sum()
    E = np.r_[F[0],(F[1:-2]+F[2:-1])/2,F[-1]]
    return density,rho,F,E


def potential(F,width,pl):
    return pl-np.r_[0.,np.cumsum((F[:-1]+F[1:])*width/2)]


def boris_z(vx,vy,Ex,Bz,h):
    # Ordinary Boris cross products specialized to Ex, Bz; vz unchanged.
    half = QM*h/2
    t = half*Bz
    s = 2*t/(1+t*t)
    ux,uy = vx+half*Ex,vy
    wx = ux+(uy-ux*t)*s
    wy = uy-(ux+uy*t)*s
    return wx+half*Ex,wy


def run(c):
    L,A,N = c['L'],c['A'],c['N']
    dt,T = c['dt'],c['T']
    pl,pr = c['phi_l'],c['phi_r']
    U,n0 = c['U'],c['n0']
    B0,b0,b1 = c['B'],c['b0'],c['b1']
    dx = L/N
    W = n0*A*dx/c['ppc']
    sigma = math.sqrt(c['temperature_eV']*E_CHARGE/M_E)
    u_grid,G,moment = source(U,sigma)
    flux = n0*moment
    rate = flux*A/W
    steps = round(T/dt)
    assert math.isclose(steps*dt,T,rel_tol=1e-12)
    width = np.full(N+1,dx)
    width[[0,-1]] *= .5
    nodes = np.linspace(0,L,N+1)
    faces = np.r_[0.,np.cumsum(width)]
    stride = max(1,round(c['sample_dt']/dt))
    hist_stride = max(1,round(c['history_dt']/dt))
    snap_steps = set(round(t/dt) for t in c['snapshots'])
    bounds = [round(t/dt) for t in c['average_bounds']]
    assert all(i%stride==0 for i in bounds)
    rng = np.random.default_rng(c['seed'])
    x,vx,vy,vz = [np.empty(0) for _ in range(4)]
    counts = np.zeros(3,dtype=np.int64) # in, left, right
    remainder = 0.
    history = [[0.,0,0,0,0]]
    profiles,snapshots = [],{}
    err = np.zeros(3)
    max_alive,max_dx_ratio,max_speed = 0,0.,0.
    inj_mom = np.zeros(2)
    den_sum = np.zeros((len(bounds)-1,N+1))
    phi_sum = np.zeros((len(bounds)-1,N+2))
    samples = np.zeros(len(bounds)-1,dtype=np.int64)
    boundary_counts = {0:counts.copy()}
    for k in range(steps):
        old = len(x)
        remainder += rate*dt
        born = int(remainder)
        remainder -= born
        if born:
            u = np.interp(rng.random(born),G,u_grid)
            vp = rng.normal(0,sigma,(born,2))
            inj_mom += [u.sum(),np.dot(u,u)]
            x = np.concatenate((x,np.full(born,L)))
            vx = np.concatenate((vx,-u))
            vy = np.concatenate((vy,vp[:,0]))
            vz = np.concatenate((vz,vp[:,1]))
        count,i,a = deposit(x,dx,N)
        density,rho,F,E = field(count,width,A,W,pl,pr)
        err = np.maximum(err,[abs(count.sum()-len(x)),np.max(np.abs(np.diff(F)-rho*width/EPS0)),abs(np.dot((F[:-1]+F[1:])/2,width)-(pl-pr))])
        Ep = (1-a)*E[i]+a*E[i+1]
        Bp = B0*((x>=b0)&(x<=b1))
        vx[:old],vy[:old] = boris_z(vx[:old],vy[:old],Ep[:old],Bp[:old],dt)
        # New particles begin synchronized; their first velocity push is half a step.
        vx[old:],vy[old:] = boris_z(vx[old:],vy[old:],Ep[old:],Bp[old:],dt/2)
        if len(x):
            max_dx_ratio = max(max_dx_ratio,float(np.max(np.abs(vx)))*dt/dx)
            max_speed = max(max_speed,float(np.sqrt(np.max(vx*vx+vy*vy+vz*vz))))
        x += vx*dt
        assert all(np.isfinite(a).all() for a in (x,vx,vy,vz))
        left,right = x<=0,x>=L
        keep = ~(left|right)
        counts += [born,np.count_nonzero(left),np.count_nonzero(right)]
        x,vx,vy,vz = x[keep],vx[keep],vy[keep],vz[keep]
        assert len(x)==counts[0]-counts[1]-counts[2]
        assert abs(counts[0]+remainder-rate*(k+1)*dt)<1e-5
        max_alive = max(max_alive,len(x))
        step = k+1
        if step%hist_stride==0 or step==steps:
            history.append([step*dt,len(x),*counts])
        if step in bounds:
            boundary_counts[step] = counts.copy()
        if step%stride==0 or step in snap_steps:
            # Diagnostic state after absorption, before the next injection.
            count,_,_ = deposit(x,dx,N)
            density,rho,F,E = field(count,width,A,W,pl,pr)
            phi = potential(F,width,pl)
            assert abs(phi[-1]-pr)<1e-9
            if step%stride==0:
                for j,(lo,hi) in enumerate(zip(bounds[:-1],bounds[1:])):
                    if lo<step<=hi:
                        den_sum[j]+=density
                        phi_sum[j]+=phi
                        samples[j]+=1
                profiles.append([step*dt,phi.min(),phi.max(),density.max()])
            if step in snap_steps:
                # x at t, v at t-dt/2.
                for name,a in zip(('x','vx','vy','vz'),(x,vx,vy,vz)):
                    snapshots[f'{name}_{step}']=a.copy()
    assert np.all(samples>0)
    assert err[0]<1e-8 and err[1]<1e-9 and err[2]<1e-9
    den_windows = den_sum/samples[:,None]
    phi_windows = phi_sum/samples[:,None]
    den_avg = den_sum.sum(axis=0)/samples.sum()
    phi_avg = phi_sum.sum(axis=0)/samples.sum()
    _,_,F_avg,E_avg = field(den_avg*A*width/W,width,A,W,pl,pr)
    stats = dict(steps=steps,dx=dx,dt=dt,W=W,sigma=sigma,flux=flux,current_A=flux*A*E_CHARGE,
        expected_per_step=rate*dt,expected_total=rate*T,injected=int(counts[0]),left=int(counts[1]),right=int(counts[2]),
        remaining=len(x),remainder=remainder,max_alive=max_alive,max_dx_ratio=max_dx_ratio,max_speed=max_speed,
        max_charge_count_error=float(err[0]),max_gauss_residual_V_m=float(err[1]),max_voltage_error_V=float(err[2]),
        injected_mean_u=float(inj_mom[0]/counts[0]),injected_std_u=float(np.sqrt(inj_mom[1]/counts[0]-(inj_mom[0]/counts[0])**2)),
        samples=samples.tolist(),window_flows=[(boundary_counts[hi]-boundary_counts[lo]).tolist() for lo,hi in zip(bounds[:-1],bounds[1:])],
        window_mean_alive=(den_windows@width*A/W).tolist(),average_alive=float(den_avg@width*A/W),
        phi_min=float(phi_avg.min()),phi_min_x=float(faces[phi_avg.argmin()]),density_max=float(den_avg.max()),density_max_x=float(nodes[den_avg.argmax()]),density_min=float(den_avg.min()),
        phi_window_maxdiff=float(np.max(np.abs(phi_windows[-1]-phi_windows[0]))),density_window_rel_l1=float(np.dot(np.abs(den_windows[-1]-den_windows[0]),width)/np.dot(den_avg,width)))
    arrays=dict(nodes=nodes,faces=faces,width=width,den_avg=den_avg,phi_avg=phi_avg,E_avg=E_avg,
        den_windows=den_windows,phi_windows=phi_windows,history=np.asarray(history),profiles=np.asarray(profiles),**snapshots)
    return stats,arrays


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('config',type=Path)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    c = json.loads(args.config.read_text())
    stats,arrays = run(c)
    args.output.mkdir(parents=True,exist_ok=True)
    (args.output/'stats.json').write_text(json.dumps(stats,indent=2)+'\n')
    np.savez_compressed(args.output/'diagnostics.npz',**arrays)
    print(json.dumps(stats,indent=2))

if __name__=='__main__':
    main()
