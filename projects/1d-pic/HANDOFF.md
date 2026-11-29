# 当前交接：最小工程骨架

状态：锁文件及 Linux 验证已提交至 PR #1；macOS 导入故障待定位，核心代码待人工审核。

## 当前任务

修复 PR #1（https://github.com/Annouimo/electric-propulsion-lab/pull/1）的 uv 安装问题，打通最小无场匀速运动示例。沿用现有开发分支 `dev/1d-pic-walking-skeleton`，不要另起重复 PR。

已知现象（研究者本地 macOS arm64、Python 3.14.7）：`uv sync --reinstall-package pic1d` 构建安装成功，`uv pip show pic1d` 显示 editable 安装在项目 .venv，解释器正确，src/pic1d 及 __init__.py 存在，但 `import pic1d` 报 ModuleNotFoundError，pytest 和示例均无法运行。sys.path 未包含 src；是否存在有效 import hook 尚未确认。根因待查，不能仅凭此断定 setuptools 或 Python 版本有问题。

## 设计约束

- 先阅读根目录 AGENTS.md、LEARNING.md、ARCHITECTURE.md、ROADMAP.md 及本项目 DESIGN.md。交接文档以 main 为准；开发前获取最新 main 上的文档，必要时将其同步至开发分支，保护已有本地修改。
- 保持 uv、src 布局与分层依赖；修复实际安装问题，不以 PYTHONPATH 或脚本修改 sys.path 作为永久方案。
- 本轮限于工程骨架、打包、验证与必要修复，不提前实现 PIC、Boris、粒子池等；不擅自改变物理模型或已确定的接口语义。
- 已存在研究者本地生成的 uv.lock 时先检查并保留有价值的修改；验证后纳入版本管理。不提交虚拟环境、运行数据、私人路径或未获公开许可的任务书和工况参数。

## 验收条件

- 定位 editable 导入失败的根因，记录证据与修复理由；若不能确认，明确说明。
- 从干净项目环境验证 `uv sync --locked`、`uv run --locked python -c "import pic1d; print(pic1d.__file__)"`、`uv run --locked pytest` 和 `uv run --locked python experiments/free_drift.py`。记录实际 Python/依赖版本、测试结果、解析解验证及未能执行的检查。
- 提交 uv.lock 和必要修复至现有 PR #1；不得自行批准或合并核心代码。
- 更正原有文档中未经实际验证的测试结论（如有），区分本地实测与推断。

## 实现反馈（Codex 填写）

- [PR #1](https://github.com/Annouimo/electric-propulsion-lab/pull/1) 的 [提交 `190207d`](https://github.com/Annouimo/electric-propulsion-lab/commit/190207d2233d368e546e29a8efe38755bfe1aefd) 新增 `uv.lock`，更新运行说明及诊断记录。工作区和 PR 分支均无已有锁文件。沿用 setuptools、`src` 布局和原始物理实现。
- 在 Linux x86_64 上使用 uv 0.13.9，分别在 CPython 3.12.14 和 3.14.7 的全新虚拟环境运行下列命令。两套环境均安装 NumPy 2.5.5 和 pytest 9.2.0，导入解析到 `src/pic1d/__init__.py`，3 项测试通过。

  ```sh
  uv sync --locked
  uv run --locked python -c "import pic1d; print(pic1d.__file__)"
  uv run --locked pytest
  uv run --locked python experiments/free_drift.py
  ```

- 示例记录两颗粒子的 11 帧位置。重读 NPZ 并对照 `x(t) = x(0) + vx*t`，两套环境的最大绝对误差均为 `2.22e-16 m`，低于 `1e-12 m` 容差。
- 原分支在两套 Linux 环境均可导入，生成的 editable `.pth` 指向 `src`。未能在 macOS arm64 执行验收，研究者原环境的根因仍未确认。[PR 运行与审核说明](https://github.com/Annouimo/electric-propulsion-lab/blob/190207d2233d368e546e29a8efe38755bfe1aefd/projects/1d-pic/docs/free-drift.md) 提供已在 Linux 执行过的只读诊断命令，可在保留故障的环境中检查 `.pth`、导入钩子和模块可发现性。

## 待讨论问题

- 在 macOS arm64 的原故障环境采集诊断结果，再以干净环境执行锁定安装验收。若故障仍在，根据证据确定修复。
- 逐行审核位置推进公式、数组形状与单位、快照记录时机和解析解验证。PR 保持草稿，等待研究者审核。
- 审核通过后，由研究者与 ChatGPT 讨论给定电磁场中的粒子运动、时间积分及下一轮任务；本轮不提前执行。
