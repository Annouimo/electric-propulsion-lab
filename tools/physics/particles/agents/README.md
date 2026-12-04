# 粒子

一维空间、三维速度（1D3V）的粒子群表示及其转换，不负责物理演化。`ParticleSet` 表示离散宏粒子集合，`ParticleDistribution` 表示归一化相空间概率分布。

## 接口

```python
from tools.physics.particles.agents.particles import ParticleDistribution, ParticleSet

distribution = ParticleDistribution.gaussian(
    x_mean=0, x_std=1e-3,  # m
    v_mean=0, v_std=1e5,  # m/s
)
x, v = distribution.sample(count, rng=rng)
p = ParticleSet.from_distribution(distribution, count, weight, rng=rng)
p = ParticleSet(x, v, weight)
p.x               # float64[N], m, writable
p.v               # float64[N, 3], m/s, writable
p.vx, p.vy, p.vz   # float64[N], m/s, writable
p.weights         # float64[N], readonly
len(p)
```

分布只描述统计规律，不含真实粒子总数、宏粒子数量或权重。当前高斯分布中位置与三个速度分量相互独立，速度均值和标准差接受标量（广播至三分量）或三分量向量；标准差非负，零表示确定值。采样使用调用者传入的 NumPy Generator，返回 float64[N] 和 float64[N, 3]，允许 count=0。分布参数在构造时固定，粒子集合不保留分布。初始化属于实验流程，粒子采样也可用于运行中的注入等场景。

权重表示每个宏粒子代表的真实粒子数，无量纲。构造时传入统一的有限正实数权重，复制输入状态并检查合法性。允许空集合，当前粒子数固定。

速度分量是对应速度列的可写视图，支持直接赋值和原地更新（如 `p.vx += dvx`），不替换整个速度数组。调用者须保持状态合法及粒子对应关系。状态的时间语义由外部物理模型定义。

## 设计理由

- **空间维度。** 一维位置是物理建模决策，而非存储限制。多维空间会影响网格、场求解、边界及粒子推进等核心算法，因此不提前预留多维位置接口，接受模型变化时的重构。
- **速度访问。** 同时保留矢量与分量接口，使叉积等矢量运算及自由漂移等分量运算都能自然表达，避免数据表示干扰物理表达。
- **分量赋值。** 保留 setter，使直接赋值与增强赋值符合自然的 NumPy 使用方式，并保持原速度数组及已有视图的共享关系。仅移除 setter 不能保护可写视图，反而可能使增强赋值在修改数据后抛出异常。
- **权重存储。** 统一权重以标量存储，通过 `np.broadcast_to` 提供只读数组访问，避免重复存储，同时保留逐粒子权重的物理语义，使未来独立权重的存储变化尽可能局部化。

## 验证

验证采样与 NumPy 一致、向量参数、独立性及统计矩、重复采样和非法输入，并保留离散状态验证。在仓库根目录运行：

```sh
uv run python -m pytest tools/physics/particles/agents
```
