# 最小运行骨架：无场匀速运动（待人工审核）

本例不是 PIC 仿真。无场、无边界、无注入，粒子数量固定。位置为一维、速度三维，SI 单位。推进公式 x_new = x + vx * dt，是恒定速度时的解析更新；速度保持不变。权重只随快照记录，不参与推进。

## 运行

在 projects/1d-pic 下执行：

```sh
uv sync
uv run pytest
uv run python experiments/free_drift.py
```

结果写到 runs/free_drift.npz，标记 model=free_drift_demo。记录包含初始和最终状态、每步时间、位置、速度、权重。分析读取不依赖仿真器。

## 人工审核顺序

1. kernels/drift.py：向量切片与位置公式。
2. domain/particles.py：形状、权重及原地更新。
3. application/config.py、simulation.py：时间约束、初始化、步进与记录时机。
4. recording/recorder.py、analysis/result.py：独立复制、保存与读取。
5. tests/test_free_drift.py 与实验脚本：解析解与历史验证。

## 暂定实现与限制

Python >=3.12，NumPy 2.x，pytest 8/9，setuptools 构建；版本选择为初始工程候选。uv.lock 尚未生成（开发环境无网络）；首次 uv sync 后需审核并提交锁文件。当前仅以已有 Python 3.13、NumPy 2.3.5、pytest 9.0.2 在本地副本运行测试，3 项通过，实验解析解检查通过；未验证 uv 安装或远端执行。

固定长度粒子数组、内存中累计的快照与 NPZ 是临时实现，不代表最终粒子池、结果格式或时间层设计。尚无完整输入配置元数据、变长记录、场求解、Boris、边界、注入和检查点。禁止把结果作为实际任务工况。下一步人工审核后研究给定电磁场中的单粒子运动。
