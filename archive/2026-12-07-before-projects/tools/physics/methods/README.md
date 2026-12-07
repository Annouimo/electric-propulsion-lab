# 物理计算方法

作用于粒子、场及网格等物理对象的计算方法。实验负责组合方法及确定具体工况。

## 自由漂移

```python
from tools.physics.methods import drift

drift(p, dt)
```

在无场、无碰撞、无边界作用下，以有限时间间隔 dt（s）原地更新 [ParticleSet](../particles/README.md) 的位置，保持速度、权重、粒子数量不变，不返回新粒子集合。实现见 [drift.py](drift/drift.py)，数学依据见[粒子运动与时间积分](motion.md)。

## 待研究的方法

以下文档保存已整理的知识及未决问题，尚无相应程序接口。

- [粒子运动与时间积分](motion.md)：蛙跳时间层、Boris 推进。
- [粒子与网格场的转换](particle_mesh.md)：沉积、局部场采样与自洽计算。
- [一维静电场计算](electrostatics.md)：泊松方程、边界及电场重建。
- [粒子源与边界](open_system.md)：注入、流出及粒子数收支。
