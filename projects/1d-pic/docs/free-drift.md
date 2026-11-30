# 最小运行骨架：无场匀速运动（待人工审核）

本例不是 PIC 仿真。无场、无边界、无注入，粒子数量固定。位置为一维、速度三维，SI 单位。推进公式 x_new = x + vx * dt，是恒定速度时的解析更新；速度保持不变。权重只随快照记录，不参与推进。

`drift(x, v, dt)` 原地更新可写浮点位置数组 `x`，不修改独立存储的 `v`，不返回新数组。`Particles.advance` 直接调用内核，保留位置数组对象；乘法仍产生临时位移数组。记录器复制快照，避免后续原地更新改变历史。粒子容器初始化先转换为独立数组并校验，再写入对象属性。

## 运行

在 projects/1d-pic 下执行：

```sh
uv sync --locked
uv run --locked python -c "import pic1d; print(pic1d.__file__)"
uv run --locked pytest
uv run --locked python experiments/free_drift.py
```

结果写到 runs/free_drift.npz，标记 model=free_drift_demo。记录包含初始和最终状态、每步时间、位置、速度、权重。分析读取不依赖仿真器。`load_result(path)` 返回 `Result`，以 `result["x"]` 等名称访问数组；当前仍一次性读入 NPZ 的全部数组并关闭文件，不提前实现惰性加载或其他存储后端。

## 人工审核顺序

1. kernels/drift.py：向量切片与位置公式。
2. domain/particles.py：形状、权重及原地更新。
3. application/config.py、simulation.py：时间约束、初始化、步进与记录时机。
4. recording/recorder.py、analysis/result.py：独立复制、保存与读取。
5. tests/test_free_drift.py 与实验脚本：解析解与历史验证。

## 安装与验证

以下环境验证记录对应原地推进修改之前的版本；此后的原地推进、初始化及 Result 接口修改需重新验证。

在 Linux x86_64 上，使用 uv 0.13.9 分别为 CPython 3.12.14 和 3.14.7 创建全新虚拟环境。按上面的命令安装 `uv.lock` 锁定的依赖（NumPy 2.5.5、pytest 9.2.0）后，两个环境均从 `src/pic1d/__init__.py` 导入，3 项测试通过。示例记录了两颗粒子的 11 帧位置，与解析解 `x(t) = x(0) + vx*t` 的最大绝对误差为 `2.22e-16 m`，容差为 `1e-12 m`。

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

项目要求 Python >=3.12，使用 NumPy 2.x、pytest 8/9 和 setuptools 构建。

固定长度粒子数组、内存中累计的快照与 NPZ 是临时实现，不代表最终粒子池、结果格式或时间层设计。尚无完整输入配置元数据、变长记录、场求解、Boris、边界、注入和检查点。禁止把结果作为实际任务工况。下一步人工审核后研究给定电磁场中的单粒子运动。
