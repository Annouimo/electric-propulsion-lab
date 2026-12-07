# Claristruct 发布验证与临时工程交接

记录日期：2026-12-03。来源为本轮知识作用域讨论之后的临时交接。研究者要求修复已计划发布版本的构建问题，并在验证后合入 main，随后明确要求正式发布。实际操作对象为 Claristruct v0.1.0，而非其他对话中的 Alpha 6/7；记录截至本对话最后一次发布验收结果，不追溯判断之后的发布状态。

## 失败并不都属于程序缺陷

原始 [标签发布流水线 46659354952](https://github.com/Annouimo/Claristruct/actions/runs/46659354952) 中 Linux x64 musl 成功，Windows x64 的 Rust 测试失败，macOS ARM64 被取消，Release 未生成。

Windows 的失败日志给出具体字节差异：测试写入包含 CRLF 的 UTF-8 源文件，读出的 Git blob 只有 LF。测试期望读取固定提交的原始字节，但 Git for Windows 的换行规范化会在 git add 时改变测试数据。问题在构造测试仓库的环境假设，并非读取 blob 的实现已将 CRLF 错误转换成 LF。

AI 在 src/git.rs 的测试 fixture 中显式设置 core.autocrlf=false，并在临时仓库 .git/info/attributes 写入 "* -text"，保留原有严格字节断言。生产代码不变。为了在发布前执行真实的分发验收，同时让 distribution.yml 在目标 main 的 PR 上运行原有三平台矩阵，正式 Release job 仍仅在标签引用上执行。

[修复提交 40be8c7](https://github.com/Annouimo/Claristruct/commit/40be8c7ecf7cdca6df5b92cf7ca556e031660f5c) 写入 dev/knowledge-presentation，创建 [PR #3](https://github.com/Annouimo/Claristruct/pull/3)。当时 AI 报告已本地复现并验证 Git 换行行为，但对话可核实的实际远端验证来自后续 CI，不把本地验证报告当作独立可复现证据。

修复后的 [PR 流水线 46660229352](https://github.com/Annouimo/Claristruct/actions/runs/46660229352) 最终 Linux 和 Windows 全部通过，macOS 仍未分配 Runner、没有执行任何步骤。研究者追问为何取消。AI 进一步核查并在当时报告 macos-14 Runner 已退役，提出使用固定的 macos-15 而不是随环境迁移的 macos-latest；此前修复 Windows 时遗漏了 Runner 生命周期检查。研究者同意。

[5c8ea93](https://github.com/Annouimo/Claristruct/commit/5c8ea93a43c620bee83967c1fce6e4ab06de31b2) 仅替换 Runner。新 [PR 流水线 46661725526](https://github.com/Annouimo/Claristruct/actions/runs/46661725526) 的 Linux musl x64、Windows x64、macOS 15 ARM64 均通过前端检查和构建、Rust 测试、Release 编译、打包、doctor 启动检查及上传。PR #3 按研究者授权合并，main 的 [337a0d7](https://github.com/Annouimo/Claristruct/commit/337a0d75cd6cc72154566cd0325a1e858eed5e96) 与已验收开发提交具有相同的 Git tree。前端、测试和打包的实际通过有 API 返回的各步骤状态支持。

## 将 CI 合并与正式发布分开

旧 v0.1.0 annotated tag 仍指向原始失败的提交 0241aee，而非通过验证的版本。研究者最初只授权修复和合并；AI 因而保留标签，不创建 Release，也不处理旧的原型 PR #1/#2。

等待三平台验证和合并时曾使用条件式自动任务。约定固定 PR head、目标 main、流水线、平台和验收步骤，失败、取消、冲突或版本变化时停止，不用其他平台的成功代替缺少的证据。更换 Runner 后才更新其目标；完成合并后停用。这里是这次外围工程交接的实际安排，不是 PIC 研究的通用自动化规范。

研究者随后明确要求发布。AI 核实旧标签尚无任何 Release，Cargo.toml 仍是 0.1.0，main 与已验证的 tree 相同。GitHub 连接器可以读标签和执行分支操作，但没有直接移动标签或触发普通 workflow_dispatch 的专门接口。为此 AI 选择在独立 [release/v0.1.0-publish](https://github.com/Annouimo/Claristruct/tree/release/v0.1.0-publish) 分支创建一次性工作流（[ce15d40](https://github.com/Annouimo/Claristruct/commit/ce15d40448a99dde29ed0fbdc8e6a97a837f3493)），不将其合入 main。

该辅助流程在明确的 contents/actions 写权限下，先核对 main、目标提交、tree、旧 tag 对象、旧 tag 的目标和尚无同名 Release，再以 force-with-lease 修正尚未正式发布的 tag。使用 GITHUB_TOKEN 的 push 不会再次触发一般的 tag push workflow，故随后显式通过 gh workflow run distribution.yml --ref v0.1.0 触发既有分发流程。实际产生 [正式发布流水线 46761131561](https://github.com/Annouimo/Claristruct/actions/runs/46761131561)，其 head 为 337a0d7；标签也解析至该提交。该方法是针对连接器限制的临时工程方案，而非已经决定保留的发布基础设施。

## 本轮结束时的发布阻塞

正式发布流水线中 Linux 与 Windows 完成构建、测试、打包和上传；macOS 15 ARM64 等待约 15 分钟后再次取消，未分配 Runner、没有步骤、日志不可得，Release job 跳过。与此前退役的 macos-14 不同，同一 macos-15 环境已经成功完成过 PR 验收；本次具体取消原因尚无充分证据，不应归因于代码错误或再次断言 Runner 已退役。

自动验收任务按约定报告失败后停止。建议仅重跑被取消的 macOS 任务，以保留另外两个平台的成功结果，但在本轮结束时尚未实际重跑。最后确认的是：代码已经合并，原 PR 三平台验收成功，正式发布标签已纠正；正式 Release 尚未生成。没有覆盖任何已发布版本，临时辅助分支未合入 main。

这一过程留下的实际区别是：原始失败日志、修复后的 PR 测试、最终分发环境、标签对应的源代码和实际 Release 资产属于不同的验证对象。前一阶段的成功不能自动证明后续阶段已经完成。此处保留工程故障和临时决策的理由，不重复每次自动检查的状态通知，也不将未完成的发布写为成功。
