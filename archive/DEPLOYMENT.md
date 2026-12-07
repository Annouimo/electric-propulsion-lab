# PIC 在线预览部署

本仓库只负责生成静态网站，由专用 Cloudflare Worker 原生 Git 集成部署。配置在仓库根，Claristruct 仍与部署平台无关。

## 构建控制

修改 preview.toml 并提交即可选择：
- tool.version：精确的 GitHub Release 版本（不带 v），不使用 latest。下载 Linux x86_64 musl 二进制和 SHA256SUMS，校验文件及 --version；资产缺失或不匹配直接失败。
- build.workspace：知识工作区相对路径。
- build.base：previous 表示实际目标第一父提交；empty 表示空树；完整 40 位提交 SHA 表示固定基准。浅克隆尝试补齐 Git 历史；取不到指定基准则失败，不偷偷替换。正式人工审核必须选合适的固定基准。
- build.interactive：默认 false。true 会从同版本标签获取 MDX builder，安装其锁定依赖，并显式授权构建所选快照（Node 24）；仅用于已审查可信内容。未迁移的基准如不支持 MDX 构建，需选可构建基准或关闭交互。

target 始终是实际 checkout 的 HEAD；Cloudflare 提供 WORKERS_CI_COMMIT_SHA 时核对一致。build-info.json 记录精确版本、base、target、分支及检查状态。check 返回 1/2 时仍尝试 build，真实构建失败则不部署。本地 Linux x86_64 可在干净的已提交工作树运行 python3 scripts/build-preview.py，再用 python3 -m http.server 4175 --directory dist 审查产物。Python >=3.11，Git >=2.45。

## Cloudflare 控制台

新建 Worker，名称 electric-propulsion-lab，连接 Annouimo/electric-propulsion-lab。当前使用 dev/1d-pic-knowledge-migration 作为专用研究 Worker 的生产构建分支，直接发布研究预览站，暂不依赖 Worker Previews 功能。这里的生产仅指 Cloudflare 部署环境，不代表 Git main 或人工审核通过。未来如需要正式成果站，另行确定独立 Worker 或分支预览方案；不要为了部署提前合并 main。

- Root directory：仓库根（留空或 .）。
- Build command：npm install --no-audit --no-fund && python3 scripts/build-preview.py
- Deploy command：npx cf deploy ./dist
- Preview command：npx cf previews deploy ./dist
- Node.js：24（设置 NODE_VERSION=24）；Python：3.12（PYTHON_VERSION=3.12）。
- 当前不依赖 Preview Builds，可关闭；只要求研究分支的原生生产构建正常触发。旧未迁移分支不能构建新站。
- 使用 cf/config 和预构建的 dist 目录，无 Worker 运行时代码。package.json 固定 cf CLI 版本；首次实际安装后可提交生成的锁文件以进一步固定间接依赖。
- 确认预览及生产域名访问控制，审查静态导出的源码和历史，之后再允许部署真实站点。域名在控制台管理，不在仓库写死。

Cloudflare 配置与工具发布均须实际验证。首次配置前确认 Claristruct v0.2.0-alpha.1 已发行且含上述资产。Release 尚未发布时构建应失败；不以旧版或临时工具代替。不将检查错误或未知当作代码审核通过。
