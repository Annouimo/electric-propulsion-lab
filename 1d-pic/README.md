# 一维静电 PIC 仿真

在一维空间、三维速度（1D3V）的模型中，研究持续注入电子在自洽电场与局部外加磁场中的演化，求稳态电势与电子数密度。

粒子状态决定空间电荷，空间电荷决定自洽电场，场影响粒子运动；开放边界允许注入与流出。这里仅说明物理耦合，不规定数值执行顺序。具体工况、模型假设及适用边界尚待确认；任务书及工况参数须确认公开权限后再补充。

当前研究：[粒子集合](particles/agents/)、[无场自由漂移](drift/drift.py)及其[验证](drift/agents/)。

[自由膨胀实验](experiments/free_expansion/run.py)：在本目录运行（当前仅推进粒子，尚未记录结果）：

```sh
uv run python -m experiments.free_expansion.run
```

在本目录运行全部现行测试：

```sh
uv run python -m pytest
```
