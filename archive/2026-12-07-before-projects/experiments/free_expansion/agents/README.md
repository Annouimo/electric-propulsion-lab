# 委托实现

遵循[实验定义](../experiment.py)与[公开接口](../README.md)，不改变初始分布、演化或观测方式。

| 内部接口 | 职责 |
| --- | --- |
| initialize(experiment) | 采样并构造 State |
| run(experiment) | 检查时间条件，独立初始化并执行固定步数循环 |
| Record(experiment) | 建立记录并保留实际运行的 Experiment |
| record.add(time, x, v) | 保存观测数据的独立副本 |

执行时先观测初始状态，再逐步推进和观测。验证解析漂移、记录所有权及重复运行的独立性。
