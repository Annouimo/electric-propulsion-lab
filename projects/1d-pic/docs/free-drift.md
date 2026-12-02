# 最小运行骨架：无场匀速运动（待人工审核）

本例不是 PIC 仿真。无场、无边界、无注入，粒子数量固定。位置为一维，速度有三个分量，采用 SI 单位。设 $x_i$ 为第 $i$ 个粒子的位置，$v_{i,x}$ 为轴向速度。匀速运动的解析更新为

$$
x_i(t + \Delta t) = x_i(t) + v_{i,x}\Delta t .
$$

[推进内核](../particles/motion/free_drift/drift.py) 只取速度数组的第 0 列，原地更新可写的浮点位置数组。位置和速度数组须独立存储，速度不变。乘法会产生临时位移数组。

## 粒子状态与时间步

[粒子容器初始化](../particles/state/particles.py) 先转换并复制位置和速度，再校验形状、有限性和权重，最后写入对象。当前粒子共享一个正权重。权重随快照记录，不参与推进。

[粒子推进](../particles/state/particles.py) 调用同一个 [推进内核](../particles/motion/free_drift/drift.py)，因此保留位置数组对象。

[时间步数](../simulation/configuration/config.py) 由总时长与步长的比值确定，要求在浮点容差内对应整数步。

[仿真单步](../simulation/loop/simulation.py) 先推进粒子，再递增步号，随后记录这一时刻的状态。

记录器 [复制快照](../diagnostics/recording/recorder.py)，避免后续原地更新改写历史。

[解析解测试](../experiments/free_drift/test_free_drift.py) 核对推进后的轴向位置，检查已有位置视图能看到更新，并验证速度数组保持原值。

## 运行

在 projects/1d-pic 下执行：

```sh
uv sync --locked
uv run --locked python -c "from particles.motion.free_drift import drift; print(drift.__file__)"
uv run --locked python -m pytest
uv run --locked python -m experiments.free_drift.run
```

结果写到 runs/free_drift.npz，标记 model=free_drift_demo。记录包含初始和最终状态、每步时间、位置、速度、权重。分析读取不依赖仿真器。[读取结果](../diagnostics/result/result.py) 返回 `Result`，以 `result["x"]` 等名称访问数组；当前仍一次性读入 NPZ 的全部数组并关闭文件，不提前实现惰性加载或其他存储后端。

## 人工审核顺序

1. particles/motion/free_drift/drift.py：向量切片与位置公式。
2. particles/state/particles.py：形状、权重及原地更新。
3. simulation/configuration/config.py、simulation/loop/simulation.py：时间约束、初始化、步进与记录时机。
4. diagnostics/recording/recorder.py、diagnostics/result/result.py：独立复制、保存与读取。
5. experiments/free_drift/test_free_drift.py 与 experiments/free_drift/run.py：解析解与历史验证。

## 历史安装与验证（迁移前）

以下环境验证记录对应原地推进修改之前的版本；此后的原地推进、初始化及 Result 接口修改需重新验证。

在 Linux x86_64 上，使用 uv 0.13.9 分别为 CPython 3.12.14 和 3.14.7 创建全新虚拟环境。按当时的命令安装 `uv.lock` 锁定的依赖（NumPy 2.5.5、pytest 9.2.0）后，两个环境均从 `src/pic1d/__init__.py` 导入，3 项测试通过。示例记录了两颗粒子的 11 帧位置，与解析解 `x(t) = x(0) + vx*t` 的最大绝对误差为 `2.22e-16 m`，容差为 `1e-12 m`。

研究者报告的 macOS arm64、CPython 3.14.7 导入失败待复现和定位。Linux 两个环境安装的 editable `.pth` 均指向项目的 `src`。如原 macOS 环境仍有故障，可在项目目录执行以下只读探针。它只输出版本和布尔值，便于判断 editable 路径是否生效或是否安装了导入钩子。

```sh
uv run --no-sync python - <<'PY'
import importlib.util
import platform
import site
import sys
from pathlib import Path

src = Path("src").resolve()
pth_files = [
    pth
    for directory in site.getsitepackages()
    for pth in Path(directory).glob("*pic1d*.pth")
]
lines = [line for pth in pth_files for line in pth.read_text().splitlines()]
print(platform.system(), platform.machine(), platform.python_version())
print("venv:", sys.prefix != sys.base_prefix, "no_site:", bool(sys.flags.no_site))
print("editable_pth:", bool(pth_files))
print("pth_points_to_src:", any(
    not line.startswith(("import ", "import\t", "#"))
    and bool(line.strip())
    and (pth.parent / line.rstrip()).resolve() == src
    for pth in pth_files for line in pth.read_text().splitlines()
))
print("pth_import_hook:", any(line.startswith(("import ", "import\t")) for line in lines))
print("src_on_path:", any(Path(entry).resolve() == src for entry in sys.path))
print("pic1d_discoverable:", importlib.util.find_spec("pic1d") is not None)
PY
```

## 暂定实现与限制

项目要求 Python >=3.12，使用 NumPy 2.x 和 pytest 8/9，由 uv 管理依赖，直接从项目根运行。

固定长度粒子数组、内存中累计的快照与 NPZ 是临时实现，不代表最终粒子池、结果格式或时间层设计。尚无完整输入配置元数据、变长记录、场求解、Boris、边界、注入和检查点。禁止把结果作为实际任务工况。下一步人工审核后研究给定电磁场中的单粒子运动。
