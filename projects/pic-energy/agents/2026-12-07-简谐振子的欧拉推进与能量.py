"""单粒子简谐振子，排除 PIC 空间离散等因素。
比较显式欧拉与先速度后位置的辛欧拉（kick-drift）。
"""
import numpy as np

dt = 0.05
steps = 400
for method in ("explicit", "symplectic"):
    x, v = 1.0, 0.0
    H, H_modified = [], []
    for step in range(steps + 1):
        H.append(0.5 * (x*x + v*v))
        H_modified.append(0.5 * (x*x + v*v - dt*x*v))
        if step == steps:
            break
        a = -x
        if method == "explicit":
            x += v * dt
            v += a * dt
        else:
            v += a * dt
            x += v * dt
    H = np.array(H)
    print(method, H.min(), H.max(), H[-1])
    print("relative energy samples:", np.round(H[::10]/H[0], 6))
    if method == "symplectic":
        assert np.allclose(H_modified, H_modified[0])

# 显式欧拉：H_next=(1+dt²)H，故能量单调增长。
# 辛欧拉：严格保持修正二次型 H_modified=H-dt*x*v/2
# （精确算术下），因此 H-H_initial=dt*x*v/2（初始 v=0）。
# x*v 随振荡正负交替，真实能量误差呈周期性波动。
# dt<2 时该二次型正定，轨道有界；不能推广为所有 PIC 工况能量守恒。
#
# 本轮实际运行 NumPy 2.3.5，t=0..20：
# explicit: H_min=0.5, H_max=H_final=1.3574458721906466
# symplectic: H_min=0.48780516518688505, H_max=0.5128205115621696,
# H_final=0.4912402245314406。
# 本轮同时复算先前 PIC 三组 dt 能量误差与最小 PIC 周期，
# 与既有记录的统计值一致，原有 PIC 断言通过。
# 此振子例子解释时间推进误差的周期性，不证明 PIC 离散能量严格守恒。
