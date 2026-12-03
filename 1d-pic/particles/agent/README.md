# 粒子集合

一维空间、三维速度的宏粒子集合，负责状态管理，不负责物理演化。

```python
from particles.agent.particles import Particles

p = Particles(x, v, weight)
p.x        # float64[N], m, writable
p.v        # float64[N, 3], m/s, writable
p.vx, p.vy, p.vz  # float64[N], m/s, writable
p.weights  # float64[N], readonly
len(p)
```

权重表示每个宏粒子代表的真实粒子数，无量纲。当前采用统一的有限正实数权重，以标量存储，通过 `np.broadcast_to` 提供只读数组访问。

构造时复制输入状态并检查合法性。允许空集合，当前粒子数固定。速度分量是对应速度列的可写视图，支持直接赋值和原地更新（如 `p.vx += dvx`），不替换整个速度数组。调用者须保持状态合法及粒子对应关系。状态的时间语义由外部物理模型定义。

提供相应测试，在 `1d-pic/` 下运行：

```sh
uv run python -m pytest particles/agent
```
