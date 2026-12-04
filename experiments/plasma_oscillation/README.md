# 等离子体振荡

周期边界、静止均匀离子背景、冷电子小幅位移扰动的一维静电 PIC 验证实验。当前方案待研究者审核，详细模型、算法及初步验证见 [research.md](research.md)。

```python
from experiments.plasma_oscillation import Experiment
record = Experiment().run()
```

在仓库根目录运行默认工况及五组对照：

```sh
uv run python -m experiments.plasma_oscillation.run
uv run python -m pytest experiments/plasma_oscillation/agents
```

[experiment.py](experiment.py) 表达条件、初始化、演化及观测。[run.py](run.py) 比较频率、理论模态、能量及电中性。

Record 保存初始帧和每个整数时间层的观测。T = steps + 1，M = cells；节点为 i * length / M，不重复周期端点。

| 属性 | 形状 | 含义 |
| --- | --- | --- |
| time | (T,) | 时间，s |
| rho | (T, M) | 总电荷密度，C/m³ |
| phi | (T, M) | 零均值电势，V |
| electric | (T, M) | 节点轴向电场，V/m |
| kinetic | (T,) | 同步电子动能，J |
| field_energy | (T,) | 单元边电场计算的离散场能，J |
| experiment | Experiment | 实际工况 |

电子数密度为 density - rho / e。每次运行独立生成记录；观测不改变推进状态。暂不保存逐粒子轨迹、文件产物或检查点。
