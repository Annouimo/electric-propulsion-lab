# 1D PIC 知识工作区改造：技术迁移交接

## 任务与并行边界

本轮只落实已经明确的技术迁移。研究者与 ChatGPT 并行讨论知识对象的实际内容、作用域、接口、阅读顺序和物理/数值设计。Codex 不需要等待完整知识框架，也不得代替研究者决定这些内容。下列知识目录为可调整的迁移暂定位置，不是最终 Schema 或领域划分。

基线：dev/1d-pic-claristruct 的 d2ebe55c45e859f0d5ab259d7a64b734487964d5（PR #2，包含 PR #1 的既有实现）。在当前独立分支施工，不修改 main，不合并原有 PR。先阅读仓库 AGENTS.md、LEARNING.md、ARCHITECTURE.md、现有设计与测试。重要代码仍需研究者人工审核；本任务不授权任何算法改动。

## 已确定的技术方向

- 保留 projects/1d-pic/ 作为独立研究项目、Claristruct 工作区及 Python 运行根目录。
- 取消 src/pic1d/ 以及 application、domain、kernels 等全局按代码类别组织的目录。知识对象目录直接置于工作区根下，代码与相应知识资源共同归属。没有必要为尚未实现的知识创建空 Python 包。
- uv 管理依赖及环境，不再安装本项目自身；在 pyproject.toml 中使用 [tool.uv] package = false，移除不再适用的 setuptools 构建配置。保留 Python 版本和依赖约束，必要时更新 uv.lock，说明具体差异，不主动升级依赖。
- 使用正常 Python 导入及模块执行，不注入 sys.path，不生成代码，不依赖 Claristruct 运行。按实际需要决定 __init__.py，避免顶层模块命名冲突。运行入口保持薄且语义明确，不能把已有实验误称为完整 PIC。

## 暂定文件迁移映射

旧路径（src/pic1d 下） -> 新路径（projects/1d-pic 下）：
- kernels/drift.py -> particles/motion/free_drift/drift.py
- domain/particles.py -> particles/state/particles.py
- application/config.py -> simulation/configuration/config.py
- application/simulation.py -> simulation/loop/simulation.py
- recording/recorder.py -> diagnostics/recording/recorder.py
- analysis/result.py -> diagnostics/result/result.py
- experiments/free_drift.py（原工作区相对路径） -> experiments/free_drift/run.py
- tests/test_free_drift.py -> experiments/free_drift/test_free_drift.py（首轮暂保留测试整体，不重写或提前拆分，最终归属随知识设计调整）

可以调整必要的技术细节，但不得自行决定完整领域对象树。保留已有函数、类、行为、注释和源码标签；仅修改目录、导入、必要的运行入口和配置。main.py 如有需要，仅委托既有自由漂移实验入口；避免复制组织逻辑。如果既有代码不适合直接委托，明确报告并保留原生模块入口即可。

## 知识与文档保护

当前 DESIGN.md、docs/free-drift.md、学习及架构原则、既有历史验证记录保留为迁移依据。允许修复因路径迁移造成的链接和运行命令失效；不替换、删减或重写实质性知识。区分历史记录与本次验证，不把以前的验证当成此次通过。旧版 Claristruct 配置及阅读入口必要时随路径修复，暂不全面切换新协议。不要自行生成大量 knowledge.toml、完整正文、最终导入关系或完整性排除清单。新的 Schema、对象边界和交互组件协议由并行设计决定；已有 Claristruct 新规范参考 https://github.com/Annouimo/Claristruct/blob/design/knowledge-workspace/KNOWLEDGE-WORKSPACE.md ，以双方后续确认的版本为准。

## 验收与交付

1. 记录迁移前基线测试（可行时），迁移后在项目根执行 uv sync --locked、uv run --locked python -m pytest，检查原有 11 项测试全部收集并通过；运行 uv run --locked python -m experiments.free_drift.run，核验原有解析解与 11 帧记录。若提供 main.py，验证 uv run --locked python main.py。保留原有误差容限和断言，不能为通过测试放宽要求。
2. 确认从工作区根直接导入、测试发现正常，不依赖 editable 安装及外部路径注入。说明 Python、uv 版本、系统、实际命令和结果；未测试平台明确标出。
3. 对照原有代码，证明除允许的导入/入口等技术变化外，核心实现未变（优先归一化导入后的 AST 或逐项 diff），说明例外。列出旧新文件映射、尚待知识归属确认的事项及新发现的问题。不擅自修复物理或设计问题。
4. 将技术迁移作为独立提交，反馈实际测试证据。可以创建待审核 PR，不得合并。待研究者与 ChatGPT 完成知识框架后，再在此技术成果上迁移正文、配置及关联；不要让两条工作流同时修改同一批正式知识对象文件。

目标是尽快获得可原生运行、行为等价、可继续重组的工程基础，而不是一次性交付完整知识工作区。Claristruct 的 Demo 与新内核仍在单独推进，不作为本轮技术迁移的前置条件。
