# 粒子

一维空间、三维速度（1D3V）的粒子群表示与采样，不负责物理演化。

```python
from tools.physics.particles import ParticleDistribution, ParticleSet
```

## 粒子分布

```python
distribution = ParticleDistribution.gaussian(
    x_mean=0, x_std=1e-3,  # m
    v_mean=0, v_std=1e5,  # m/s
)
x, v = distribution.sample(count, rng=rng)
```

分布采用归一化概率语义，独立于真实粒子总数、宏粒子数量及权重。当前位置与三个速度分量相互独立，均为高斯分布；速度均值和标准差接受标量（广播至三分量）或三分量向量。参数有限，标准差非负（零表示确定值），构造后固定。采样使用调用者传入的 NumPy Generator，返回 float64[N] 和 float64[N, 3]；count 为非负整数。

## 粒子集合

```python
p = ParticleSet(x, v, weight)
p = ParticleSet.from_distribution(distribution, count, weight, rng=rng)
len(p)
```

| 属性 | 形状 | 含义 |
| --- | --- | --- |
| x | (N,) | 位置，m |
| v | (N, 3) | 速度，m/s |
| vx, vy, vz | (N,) | 速度分量，m/s |
| weights | (N,) | 每个宏粒子代表的真实粒子数，无量纲 |

数组均为 float64。构造时复制输入位置与速度并检查有限性、形状及数值类型；权重为统一的有限正实数。粒子数固定，允许空集合；粒子集合不保留分布对象。

位置和速度可原地修改，权重只读。速度分量为对应速度列的可写视图，支持直接赋值及原地更新，不替换整个速度数组。调用者须保持状态合法及粒子对应关系，时间语义由外部物理模型定义。

设计依据见 [design.md](design.md)；[粒子统计](statistics.md)与[动态粒子集合](population.md)记录后续研究所需的知识，目前尚无相应的公开实现。
