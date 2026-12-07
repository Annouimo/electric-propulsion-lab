# Codex 任务：持续知识预览

依据 WORKFLOW.md，配置 PIC 的持续预览。仅处理构建、验证、预览工作流，不自行设计知识内容或修改核心 Python。当前研究分支 dev/1d-pic-knowledge-migration；首先核对实际最新提交与并行任务。Claristruct 已实现新协议的基线为 Annouimo/Claristruct 7298aaffd3238ee2c1c2652610ca98b58f930f54（PR #5）；核对后固定可复现工具版本，不依赖未发布的 latest。参考其 DEVELOPMENT.md 和 WORKSPACE-MIGRATION.md。

- 在 projects/1d-pic 工作区运行新工具 check 和 build，分别保留退出状态与诊断；可阅读的不完整知识允许构建。不得补写虚假结论、擅自排除代码或放宽检查。先用独立 HTTP 静态目录验收，含完整对象目录、版本信息、未关联变化和诊断。
- 采用项目专用 Cloudflare Worker + Workers Static Assets + Workers Builds 原生 GitHub 集成，由研究者连接仓库、设置生产分支和启用开发分支 Preview Builds。无需额外 GitHub Actions 部署、Webhook、上传服务或集中 Demo Worker。main 目前未迁移，不要求其生产构建通过，不提前合并；当前先验收 dev/1d-pic-knowledge-migration 的分支预览。Worker 名称、域名及发布权限由研究者确认，不擅自创建资源或上传。
- 提供仓库级最小构建脚本与必要静态资产配置；遵循当前 Cloudflare CLI 配置规范，名称须与用户实际 Worker 一致，未确定名称时提供明确待填设置。构建根建议仓库根，目标项目 projects/1d-pic，输出到不纳入知识覆盖的独立生成目录。核对 Cloudflare 构建环境、Git 历史可用性、固定 Claristruct 二进制或构建方式、依赖缓存与耗时；当前无正式发行版，不假设已有可下载二进制。以实际提交为目标，日常基准优先上一提交（保证该提交存在，否则明确使用 empty 或取得必要历史）；正式审核基准另行指定。不将检查诊断误作构建失败。失败时保留上次有效部署并报告实际版本；使用平台原生分支预览管理，不自行建设状态服务。提供生产与预览命令、Build 设置和实际验证证据。
- 先核验静态包包含哪些源码、原始变化、资源和历史。未经研究者确认发布范围及访问控制，不上传真实内容；可先用已授权示例或本地验证。不要把密钥写入 Git，不请求超出必要范围的凭据。默认不构建 MDX，若以后使用交互，须明确授权并审查。
- 交付实际命令、工具版本、CI/部署配置或需要用户完成的最少设置、静态子路径验收、检查诊断、实际预览地址（仅成功验证后提供）及失败/未知项。没有权限或部署凭据时如实报告，不能声称已上线。不要合并 main。
