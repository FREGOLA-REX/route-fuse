# codex-plan-router 开源增长与搜索可见性方案

## 当前判断

仓库已经 public。2026-12-30 的 Search Console URL Inspection 已显示 Plan Relay 根 URL 已收录到 Google。当前公开品牌为 Plan Relay，仓库 slug 仍保留 `codex-plan-router`，Pages、sitemap、beta3 Release 和 Search Console property 已完成配置。更名不能保证索引，还会破坏已有链接，所以继续保留 `codex-plan-router` slug。

对外品牌采用 **Plan Relay**，仓库名继续保留 `codex-plan-router` 以保持现有链接和搜索信号。首屏同时使用 `Codex Plan failover`、`CC Switch subscription routing`、`Gemini CLI`、`Antigravity CLI` 和 `local AI CLI routing`。README、GitHub description、topics、canonical、JSON-LD、sitemap 和 robots 已统一到这个入口。客户端能力按真实适配器收据分层描述，不把发现或协议检查写成完整的写入与恢复支持。

## 三十天行动

### 第 1 周

- 更新 GitHub description、README 首屏和 topic，加入 local AI CLI routing、model failover、OpenAI Responses、CC Switch、macOS 等准确关键词。
- 增加一个独立产品页，包含 canonical URL、Open Graph、`SoftwareApplication` JSON-LD、robots.txt、sitemap.xml、安装页、架构页和验收页。
- 增加真实版本页和下载校验，首页只展示已经通过验收的能力。
- 在 README、release notes 和技术文档中互相链接，形成稳定的内部链接结构。

### 第 2 周

- 在项目作者维护的技术博客或 GitHub Pages 发布一篇根因文章，解释本地路由、credential lease、会话连续性和恢复边界。
- 向 CC Switch、Codex、CLIProxyAPI 相关的公开讨论提交一篇有上下文的技术介绍。每个平台只发一次，避免复制粘贴。
- 发布一个小型真实验收报告，明确 Plan 到 Plan 和 Plan 到 API 的环境、模型、时间和未覆盖项。

### 第 3 周

- 用 Google Search Console 验证自有站点并提交 sitemap。
- 检查 `site:` 查询、索引覆盖、查询词、下载和 issue 转化。
- 通过 release、文档引用和真实用户教程获得外部链接，不使用自动评论、批量私信或虚假 star。

### 第 4 周

- 根据查询词和安装转化改写标题与首屏，不修改仓库 slug。
- 发布一个可复现的跨 CLI adapter 里程碑，只有真实 E2E 通过的客户端才加入首页支持列表。
- 把增长指标写入每周报告。核心指标是独立访问、release 下载、安装成功率、真实 issue、贡献者和重复使用，不把 star 单独当作产品价值。

## 内容模板

每次发布只回答一个清晰问题。文章结构包含用户问题、当前限制、架构图、真实测试证据、安装步骤、已知边界和下一步。所有截图和日志脱敏，不包含账号、token、提示词或私人路径。

## 不做的推广

不购买 star，不自动灌水，不伪造媒体报道，不把模拟 failover 写成真实额度耗尽，不用“支持所有 CLI”“无限额度”或“完全隐身”这类无法证明的表述。

## 衡量方式

每周记录 Search Console 查询词和点击、GitHub clone 与 release 下载、安装成功率、issue 的有效复现率、文档到安装的转化和贡献者反馈。搜索引擎索引没有固定时限，三十天数据不足时不急于更名。
