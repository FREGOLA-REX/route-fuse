# route-fuse 开源增长与搜索可见性方案

## 当前判断

仓库已经 public。当前公开品牌和仓库 slug 都是 `route-fuse`，Pages、sitemap、beta6 Release 和 Search Console property 已完成配置。新 Pages property 已通过 HTML 文件自动完成所有权验证，`sitemap.xml` 已成功提交。2026-12-30 的 URL Inspection 已明确返回“网址已收录到 Google”和“网页已编入索引”。普通 Google 搜索也已经能返回 RouteFuse Pages 根页面和架构页。Google 结果仍会有延迟，普通搜索的排名和覆盖范围需要持续观察，不能把一次查询当成稳定排名。

对外品牌和仓库统一采用 **RouteFuse**，首屏同时使用 `Codex Plan failover`、`CC Switch subscription routing`、`Gemini CLI`、`Antigravity CLI` 和 `local AI CLI routing`。README、GitHub description、topics、canonical、JSON-LD、sitemap 和 robots 已统一到这个入口。客户端能力按真实适配器收据分层描述，不把发现或协议检查写成完整的写入与恢复支持。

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

- 已用 Google Search Console 验证 RouteFuse Pages property 并提交 sitemap。
- 已对根页面和架构页执行 URL Inspection。根页面当前显示已收录，架构页已能出现在 `site:fregola-rex.github.io/route-fuse` 的普通搜索结果中。
- 后续检查 `site:` 查询、索引覆盖、查询词、下载和 issue 转化。GitHub 仓库本身的 `site:github.com/FREGOLA-REX/route-fuse` 结果尚未观察到，不能把 Pages 收录写成仓库页已经收录。
- Pages 已加入 IndexNow key 文件。首页和架构页会通过 IndexNow 提交给支持该协议的搜索引擎，提交结果仍按各搜索引擎的实际抓取结果记录。
- 通过 release、文档引用和真实用户教程获得外部链接，不使用自动评论、批量私信或虚假 star。

### 第 4 周

- 根据查询词和安装转化改写标题与首屏，保持 `route-fuse` 作为唯一公开仓库 slug。
- 发布一个可复现的跨 CLI adapter 里程碑，只有真实 E2E 通过的客户端才加入首页支持列表。
- 把增长指标写入每周报告。核心指标是独立访问、release 下载、安装成功率、真实 issue、贡献者和重复使用，不把 star 单独当作产品价值。

## 内容模板

每次发布只回答一个清晰问题。文章结构包含用户问题、当前限制、架构图、真实测试证据、安装步骤、已知边界和下一步。所有截图和日志脱敏，不包含账号、token、提示词或私人路径。

## 不做的推广

不购买 star，不自动灌水，不伪造媒体报道，不把模拟 failover 写成真实额度耗尽，不用“支持所有 CLI”“无限额度”或“完全隐身”这类无法证明的表述。

## 衡量方式

每周记录 Search Console 查询词和点击、GitHub clone 与 release 下载、安装成功率、issue 的有效复现率、文档到安装的转化和贡献者反馈。搜索引擎索引没有固定时限，三十天数据不足时不急于更名。

## 2026-12-30 IndexNow receipt

The deployed key URL returned HTTP 200. A JSON batch containing the Pages root and architecture page was submitted to `https://api.indexnow.org/indexnow` and returned HTTP 202 on 2026-12-30T13:50:05Z. The complete request and response evidence is stored in `output/indexnow-submission-20261230.json`. HTTP 202 means the request was accepted for processing, not that a page has already been indexed.

## 2026-12-31 publication receipt

The first current beta6 Show and tell post was published at [GitHub Discussions #2](https://github.com/FREGOLA-REX/route-fuse/discussions/2). Hacker News requires a separate login, Reddit stopped at human verification, and DEV Community requires an explicit GitHub OAuth authorization. No post was sent to those channels without the required account state. The batch receipt is `output/routefuse-growth-publication-20261231.md`.
