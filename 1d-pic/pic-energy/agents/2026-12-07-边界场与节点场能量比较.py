"""同一条蛙跳 PIC 轨迹上比较边界场能与节点场能，不改变受力。
对于 E_i=(F_i+F_{i+1})/2，周期边界下
U_F-U_E=dx/8 * sum((F_{i+1}-F_i)**2)=dx**3/8 * sum(rho_i**2)。
平均再平方小于等于平方再平均；这是诊断差异，不是实际能量耗散。
"""
import numpy as np

def run(N=64,h=0.0125,M=4096):
    L=2*np.pi; dx=L/N; q,m=-L/M,L/M
    x0=np.arange(M)*L/M; x=(x0+0.05*np.sin(x0))%L; v=np.zeros(M)
    history=[]; steps=round(20/h)
    for n in range(steps+1):
        s=x/dx; i=np.floor(s).astype(int)%N; u=s-np.floor(s); j=(i+1)%N
        Q=np.bincount(i,weights=q*(1-u),minlength=N)
        Q+=np.bincount(j,weights=q*u,minlength=N)
        rho=Q/dx+1
        F=np.concatenate(([0.],np.cumsum(rho*dx))); F-=F[:-1].mean()
        E=(F[:-1]+F[1:])/2
        a=q/m*((1-u)*E[i]+u*E[j])
        assert np.isclose(Q.sum(),M*q) and np.isclose(F[0],F[-1]) and np.isclose(E.mean(),0)
        if n==0: v-=a*h/2
        v_sync=v+a*h/2
        K=0.5*m*np.sum(v_sync**2)
        UF=0.5*dx*np.sum(F[:-1]**2)
        UE=0.5*dx*np.sum(E**2)
        D=dx/8*np.sum(np.diff(F)**2)
        assert np.isclose(UF-UE,D,rtol=1e-10,atol=1e-15)
        history.append([K,UF,UE,D])
        if n==steps: break
        v+=a*h; x=(x+h*v)%L
    t=np.arange(steps+1)*h
    K,UF,UE,D=np.array(history).T
    HF=K+UF; HE=K+UE
    return t,HF,HE,D

if __name__=='__main__':
    print('numpy',np.__version__)
    for N in (32,64,128,256):
        t,HF,HE,D=run(N)
        ef=100*(HF/HF[0]-1); ee=100*(HE/HE[0]-1)
        print(N,'HF0',HF[0],'HE0',HE[0],'difference %',100*D[0]/HF[0], 'F range',ef.min(),ef.max(),'E range',ee.min(),ee.max())
        if N==64:
            print(list(zip(t[:481:40].tolist(),np.round(ef[:481:40],6).tolist(),np.round(ee[:481:40],6).tolist())))

# 本轮实际执行相同计算，NumPy 2.3.5，所有断言通过。
# N     maxabs HF误差(%)     maxabs HE误差(%)   初始(UF-UE)/HF0(%)
# 32    0.64598419          0.34159760         0.96250117
# 64    0.16475103          0.07682945         0.24121367
# 128   0.04428186          0.01617785         0.06034087
# 256   0.01397091          0.00112114         0.01508918
# 各自以各自初始总能量归一化。64 格时 HF 主要负偏差，HE 主要正偏差。
# HE 波动更小不证明其是正确的离散能量；细网格结果可能含时间、空间误差抵消。
# 下一步用功与势能变化的关系判断粒子力是否与离散场能相容。
# 未修改 minimal-pic 或现有推进算法。
