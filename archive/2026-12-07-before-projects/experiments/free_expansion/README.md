# 自由膨胀

研究无场、无碰撞、无边界作用下粒子群的自由膨胀。

## 实验

```python
from experiments.free_expansion import Experiment

# 按 experiment.py 与 run.py 指定条件
experiment = Experiment(...)
record = experiment.run()
```

[experiment.py](experiment.py) 定义条件、推进与观测，[run.py](run.py) 给出实际工况与用法。在仓库根目录运行：

```sh
uv run python -m experiments.free_expansion.run
```

## 观测数据

| 属性 | 形状或类型 | 含义 |
| --- | --- | --- |
| record.time | (T,) | 时间，s |
| record.x | (T, N) | 粒子位置，m |
| record.v | (T, N, 3) | 粒子速度，m/s |
| record.experiment | Experiment | 实际运行所用的不可变实验对象 |

数组为 float64，T = steps + 1，N 为宏粒子数量。包含初始状态和每次推进后的同步状态，各帧粒子顺序一致。每次运行独立初始化；读取数组不会修改已保存的观测。实验条件直接通过 `record.experiment` 访问（如 `record.experiment.dt`）。

当前仅支持内存记录。数学依据与研究问题见 [research.md](research.md)。
