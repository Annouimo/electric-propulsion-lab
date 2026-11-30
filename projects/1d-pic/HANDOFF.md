# 当前交接：最小工程骨架

状态：Linux 与 macOS 的锁定环境验收已通过。macOS 使用仓库外的虚拟环境，核心代码待人工审核。

## 当前任务

修复 PR #1（https://github.com/Annouimo/electric-propulsion-lab/pull/1）的 uv 安装问题，打通最小无场匀速运动示例。沿用现有开发分支 `dev/1d-pic-walking-skeleton`，不要另起重复 PR。

研究者原先在 macOS arm64 的项目内 `.venv` 遇到 editable 导入失败。诊断和仓库外新环境的验收结果见实现反馈。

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
- 研究者在 macOS arm64、CPython 3.14.7 上使用 `UV_PROJECT_ENVIRONMENT` 在仓库外新建虚拟环境。NumPy 2.5.5、pytest 9.2.0。锁定安装和 editable 导入通过，3 项测试通过，示例生成 11 帧并通过解析解检查。原 `.venv` 中的 editable `.pth` 带有 `UF_HIDDEN`，CPython 启动时跳过该文件。清除标志曾恢复导入，之后原环境再次出现导入失败。设置隐藏标志的来源及复发时的文件状态尚未查明。参见 [uv #16977](https://github.com/astral-sh/uv/issues/16977)。

## 待讨论问题

- 逐行审核位置推进公式、数组形状与单位、快照记录时机和解析解验证。PR 保持草稿，等待研究者审核。
- 审核通过后，由研究者与 ChatGPT 讨论给定电磁场中的粒子运动、时间积分及下一轮任务；本轮不提前执行。
