"""Boris-B：非相对论速度推进，E/B 为给定三维场。
电场半步—磁场旋转—电场半步；输入输出可对应蛙跳的半整数时间层。
磁场步满足 w-u=(q/m)*h*cross((u+w)/2,B)，
因此 (w-u)·(w+u)=0，磁场保持速率。
实际磁旋转角大小为 2*atan(|q/m|*|B|*h/2)，不是精确回旋角。
参考 https://www.particleincell.com/2011/vxb-rotation/
本轮只验证速度推进核心，尚未接入完整位置/场循环。
"""
import numpy as np


def boris(v, E, B, q_over_m, h):
    half = q_over_m*h/2
    vm = v + half*E
    t = half*B
    s = 2*t/(1+np.dot(t,t))
    vp = vm + np.cross(vm,t)
    vplus = vm + np.cross(vp,s)
    return vplus + half*E


if __name__ == "__main__":
    h = 0.05
    v0 = np.array([1.,0.,.3])
    q_over_m = -1.
    E = np.zeros(3)
    B = np.array([0.,0.,1.])
    v = v0.copy()
    vmaxerr = residual = 0.
    for n in range(400):
        vn = boris(v,E,B,q_over_m,h)
        vmaxerr = max(vmaxerr,abs(np.dot(vn,vn)-np.dot(v0,v0)))
        residual = max(residual,np.linalg.norm(vn-v-q_over_m*h*np.cross((v+vn)/2,B)))
        v = vn
    print("B only max speed squared error",vmaxerr,"midpoint residual",residual,"v_final",v)
    print("first step",boris(v0,E,B,q_over_m,h),"exact",np.array([np.cos(h),np.sin(h),.3]))
    v = v0.copy()
    E = np.array([.4,-.2,.1])
    B = np.zeros(3)
    for n in range(400):
        v = boris(v,E,B,q_over_m,h)
    print("E only final",v,"exact",v0+q_over_m*20*E,"error",np.max(np.abs(v-(v0+q_over_m*20*E))))
    E = np.array([1.,0.,0.])
    B = np.array([0.,0.,1.])
    v = np.array([0.,-1.,0.])
    print("crossed E B drift",boris(v,E,B,q_over_m,h),"error",np.max(np.abs(boris(v,E,B,q_over_m,h)-v)))

# 2026-12-08 在容器 NumPy 2.3.5 中实际执行同一计算核心：
# B only max speed squared error 8.881784197001252e-16
# midpoint residual 7.850462293418876e-17
# first step [0.99875078 0.04996877 0.3]; exact [0.99875026 0.04997917 0.3]
# E only final [-7. 4. -1.7]; exact same; max error 1.0391687510491465e-13
# crossed E B drift [0. -1. 0.]; error 0.
# 下一步：理解旋转公式的直接求解（若有疑问），接入一维位置更新与半步初始化，完成基本轨迹验证。
