"""简谐振子 a=-x，比较辛欧拉与速度 Verlet。
速度 Verlet：半步更新速度、整步更新位置、按新位置再更新半步速度。
三个子过程合成一个时间步，不是经过 2dt。与 PIC 中的蛙跳时间推进密切相关。
本例只研究时间离散，不修改 PIC。
"""
import numpy as np

for h in (0.05, 0.025, 0.0125):
    for method in ("symplectic", "verlet"):
        x, v = 1.0, 0.0
        H = []
        for i in range(round(20/h)+1):
            H.append((x*x+v*v)/2)
            if i == round(20/h):
                break
            if method == "symplectic":
                v -= h*x
                x += h*v
            else:
                v -= h*x/2
                x += h*v
                v -= h*x/2
        err = (np.array(H)/H[0]-1)*100
        print(h, method, err.min(), err.max(), np.max(np.abs(err)))

# 本轮实际在 Python/NumPy 环境运行相同计算核心，t=0..20。
# h          辛欧拉最大绝对相对误差(%)     Verlet 最大绝对相对误差(%)
# 0.05       2.5641023124339135            0.062499374441304933
# 0.025      1.2658227506554542            0.015624828843152638
# 0.0125     0.6289287002881006            0.0039062499211817148
# 辛欧拉误差随 dt 减半近似减半，Verlet 约变为四分之一。
# 这里仅为固定振子初始条件的能量诊断；并非一般系统的误差证明。
# 下一步理解对称性和半时间层，随后将速度 Verlet 或等价蛙跳形式引入 PIC，
# 比较同一时刻的速度与电场能，不预先断言空间离散误差消失。
