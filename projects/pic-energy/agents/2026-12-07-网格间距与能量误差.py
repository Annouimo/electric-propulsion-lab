"""固定蛙跳时间推进、dt=0.0125、M=4096 和模拟时长 20，
仅改变空间网格数。沿用边界电场能诊断。
"""
import numpy as np

def run(N, h=0.0125, M=4096):
    L=2*np.pi
    dx=L/N
    q,m=-L/M,L/M
    x0=np.arange(M)*L/M
    x=(x0+0.05*np.sin(x0))%L
    v=np.zeros(M)
    H=[]
    steps=round(20/h)
    for n in range(steps+1):
        s=x/dx
        i=np.floor(s).astype(int)%N
        u=s-np.floor(s)
        j=(i+1)%N
        Q=np.bincount(i,weights=q*(1-u),minlength=N)
        Q+=np.bincount(j,weights=q*u,minlength=N)
        rho=Q/dx+1
        F=np.concatenate(([0.],np.cumsum(rho*dx)))
        F-=F[:-1].mean()
        E=(F[:-1]+F[1:])/2
        a=q/m*((1-u)*E[i]+u*E[j])
        assert np.isclose(Q.sum(),M*q)
        assert np.isclose(F[0],F[-1])
        assert np.isclose(E.mean(),0)
        if n==0:
            v-=a*h/2
        v_sync=v+a*h/2
        K=0.5*m*np.sum(v_sync**2)
        U=0.5*dx*np.sum(F[:-1]**2)
        H.append(K+U)
        if n==steps:break
        v+=a*h
        x=(x+h*v)%L
    H=np.array(H)
    return 100*(H/H[0]-1)

if __name__=='__main__':
    print('numpy', np.__version__)
    for N in (32,64,128,256):
        e=run(N)
        print(N, 'min/max/maxabs', e.min(),e.max(),np.abs(e).max(),'samples',np.round(e[:481:40],6).tolist())

# 实际执行此脚本，NumPy 2.3.5，四组原有断言均通过。
# N       最大绝对相对能量误差 (%) 
# 32      0.6459841869796201
# 64      0.16475102517119478
# 128     0.044281862349593304
# 256     0.013970913906546922
# 64 格结果复现此前蛙跳试验。
# 粗网格下 dx 减半，最大误差约变为四分之一；细网格下比例偏离。
# 结果支持误差与空间离散有关，但尚不能断定严格空间收敛阶或具体来源。
# M 固定意味着每格平均粒子数随 N 变化；时间误差也尚未消失。
# 下一步考察 F 边界场到 E 节点场的平均，以及场能与粒子受力的一致性。
