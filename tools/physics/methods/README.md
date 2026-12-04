# 物理计算方法

作用于粒子、场及网格等物理对象的计算方法。实验负责组合方法及确定具体工况。

## 自由漂移

```python
from tools.physics.methods import drift

drift(p, dt)
```

在无场、无碰撞、无边界作用下，以有限时间间隔 dt（s）原地更新 [ParticleSet](../particles/README.md) 的位置，保持速度、权重、粒子数量不变，不返回新粒子集合。实现见 [drift.py](drift/drift.py)，数学依据见[粒子运动与时间积分](motion.md)。

## 周期静电 PIC 的局部计算方法

```python
from tools.physics.methods.periodic_pic import deposit, gather, solve
rho = deposit(x, charges, length, cells, area)
phi, electric = solve(rho, length, epsilon, neutral_atol=0.0)
values = gather(x, electric, length)
```

[实现](periodic_pic.py) 仅适用于 [0, length) 的周期均匀网格。M = cells 个独立节点，dx = length / M；域外位置按周期折回。调用方提供正的有限长度、面积和介电常数、至少四个节点，以及有限一维数组：x 和 charges 等长，rho 和节点 values 长 M。charges 是逐宏粒子实际电荷（C），deposit 返回体电荷密度（C/m³），按相邻两节点线性权重分配并除以 area * dx；gather 使用同一组权重。

solve 以 FFT 对角化周期中心差分负拉普拉斯，其第 j 模特征值为 4 sin²(πj/M) / dx²。零模要求电中性，平均电荷仅可在给定绝对容差（C/m³）与 1e-12 倍最大绝对电荷密度二者较大者以内舍去；电势取零均值，electric 为电势中心差分的负值。交错边场与节点场不混同。当前使用见[等离子体振荡](../../../experiments/plasma_oscillation/research.md)，不推广为开放边界方案。

## 进一步研究

以下文档保存更一般的知识及未决问题，周期模型以本页现行方法及具体实验为准。

- [粒子运动与时间积分](motion.md)：蛙跳时间层、Boris 推进。
- [粒子与网格场的转换](particle_mesh.md)：沉积、局部场采样与自洽计算。
- [一维静电场计算](electrostatics.md)：泊松方程、边界及电场重建。
- [粒子源与边界](open_system.md)：注入、流出及粒子数收支。
