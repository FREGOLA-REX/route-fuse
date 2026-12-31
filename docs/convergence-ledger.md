# RouteFuse Convergence Ledger

日期：2026-12-31

持久目标的唯一入口是 [docs/routefuse-goal.md](routefuse-goal.md)。这份 ledger 是 RouteFuse 的唯一持续验收计划和证据索引。它把设计正确性、实际使用正确性和结果质量分开记录。任何一项能力只有三项都通过，才可以标记为 accepted。

## 1. 持久目标

把 RouteFuse 做成一个 macOS 本地 AI CLI 路由控制面，能够在保持原生 CLI 凭据和配置所有权的前提下，完成 Codex、Antigravity CLI 和 Gemini CLI 的发现、协议归一化、可审计失败切换、恢复边界和安装使用。发布文档只声明真实证据支持的能力。

当前产品边界如下。

- Codex 负责当前已验收的 Plan、API standby、CC Switch 联动、历史连续性和 `persistent` 兼容。
- Antigravity CLI 负责自己的登录和配置。RouteFuse 当前只验收发现、原生 `stream-json` 和内存级自动切换成功路径。
- Gemini CLI 负责自己的登录和配置。RouteFuse 当前只验收发现、原生协议到达、认证失败收据和切换边界。
- Router Core 是唯一的路由决策者。
- CLI adapter 只负责发现、协议、事件和明确声明的配置能力。
- CC Switch 是账号、刷新凭据和 Codex 原生配置的唯一所有者。
- RouteFuse 不复制 refresh token，不把模拟失败写成真实配额耗尽，不把 fixture 写成外部产品证据。

## 2. 三维度验收原则

### D1 设计是否合理

检查模块边界、唯一 owner、状态机、能力矩阵、凭据边界、幂等性、失败语义、信息注入和收据结构。要求新规则进入正确 owner，不能在调用点复制一份决策逻辑。

### D2 按设计是否正确使用

使用真实安装产物、真实 CLI 可执行文件、真实本机配置所有权、真实认证状态、真实本地服务和 Ego Lite 的真实浏览路径。检查命令参数、权限、环境、恢复操作、浏览器交互、安装步骤和停止清理是否符合产品设计。

### D3 结果质量是否符合预期

检查真实模型输出、事件归一化、provider 选择、上下文连续性、工具副作用、用户可见状态、失败提示、恢复结果、延迟和证据完整性。结果不是只看退出码，必须核对输出质量和链路事实。

## 3. 证据等级

| 等级 | 含义 | 可用于发布声明 |
|---|---|---|
| R0 | 纯静态审计或单元测试 | 只能证明局部代码契约 |
| R1 | 本地 fixture、loopback 或故障注入 | 只能证明协议和拒绝边界 |
| R2 | 真实本机 CLI、真实本机服务或真实安装产物 | 可以证明本机真实路径 |
| R3 | 真实模型请求经过前后端和本地控制面 | 可以证明该模型、账户和环境下的真实结果 |
| R4 | Ego Lite 真实浏览交互和可重复用户路径 | 可以证明页面、安装入口和用户操作链路 |
| R5 | 多个独立真实环境或外部用户 cohort | 可以证明跨环境稳定性和真实使用反馈 |

每个 case 必须明确记录等级。R1 不能替代 R2 或 R3，R2/R3 不能替代 R5。

## 4. 批次计划

### B0 基线和四维清理

- 固定 checkout、分支、版本、CLI 版本、macOS 版本和本地凭据 owner。
- 删除过时代码、过时测试、过时文档和临时产物。
- 检查残留进程、LaunchAgent、临时目录和未授权的敏感文件。
- 运行 `pytest`、源文件审计、compile/import 检查和差异审计。

### B1 模块和契约

- `ClientAdapter`、`ProtocolAdapter`、Router Core、Receipt Store、CC Switch bridge、Installer 的 owner 审计。
- 请求归一化、developer items 保留、未知字段拒绝、事件序号、错误分类、脱敏和幂等。
- `persistent` 的原始字段、映射值、developer instructions、catalog 边界和 receipt。
- Codex 配置 restore 的备份、竞争 owner、后续无关设置和重复执行。

### B2 真实 CLI 发现和协议

- Codex、Antigravity CLI、Gemini CLI 的版本发现和 capability matrix。
- 真实 headless 参数、stdout/stderr、退出码、JSONL 解析、warning、error 和 malformed event。
- 原生认证成功、认证失败、登录等待、权限拒绝、模型不可用和工具权限提示。
- 真实响应与 normalized event 的字段、顺序和完成状态逐项核对。

### B3 `persistent` 真实链路

- 真实 Codex CLI → RouteFuse → CLIProxyAPI → 真实 Plan 模型请求。
- 对比请求前后的 reasoning boundary、developer items、model、session 和最终输出。
- 验证未知 reasoning 值不会静默降级。
- 验证 API fallback 在没有可用授权前保持明确拒绝，不能写成已完成。

### B4 真实路由和自动切换

- Plan → Plan、Plan → API、API → Plan。
- 已开始输出前的真实失败和可证明重放。
- 首 token 后断流、工具调用中断、部分文本输出、重复提交和未知副作用。
- 真实 provider、credential lease、model、session、首 token、完成时间和最终 receipt。
- 自然额度从可用到耗尽、额度恢复、冷却结束和回切。fixture 结果单独记录。

### B5 会话连续性和恢复

- 同一 native thread 的用户上下文、模型、developer items 和 history group。
- Router、CLI、engine、CC Switch 任一进程退出后的恢复。
- 竞争配置 owner、手动修改、服务重启、LaunchAgent 重启和卸载。
- 未知发送结果不自动重发，已经产生工具副作用的请求不重复执行。

### B6 工具、多模态和长上下文

- 无工具、单工具、多个工具、工具拒绝、工具超时、工具返回错误。
- 图像输入、附件缺失、超大输入、长上下文、unicode、中文英文混合和多轮追问。
- 校验工具事件、参数、权限、结果、输出质量和重复副作用。
- Codex、Antigravity 和 Gemini 的能力差异必须在 receipt 中显式显示。

### B7 安装、设置和真实用户交互

- 从下载 ZIP、校验 SHA-256、运行安装器、启动 companion、打开设置页到第一次请求。
- Ego Lite 真实打开 GitHub、Pages、release、README、AI setup 和本地 settings 页面。
- 真实点击、填写、状态刷新、错误提示、restore、stop 和卸载。
- 验证页面上的支持声明、限制、下载链接、canonical、robots 和 sitemap 与实际行为一致。
- 记录截图、页面 URL、时间、版本、浏览器状态和可复现步骤。

### B8 对抗式审核和回归

- 恶意或错误的 CLI 输出、JSONL 截断、超长字段、未知事件、异常退出和慢响应。
- 本地端口冲突、Host/Origin 攻击、代理污染、权限撤销、凭据过期、catalog 回滚和磁盘写入失败。
- 通过真实路径复测之前发现的每个根因，同时增加一个与根因相邻的 corner case。
- 任何修复都必须重跑受影响批次和跨模块回归批次，不能只改一个断言。

## 5. 当前批次状态

| 批次 | 当前状态 | 证据 |
|---|---|---|
| B0 | 通过（待本地提交） | 42/42、135-file worktree source audit（含旧句柄/无关项目名/内部模型代号拦截）、compile、JS 语法检查及 diff 检查全部通过 |
| B1 | 部分通过 | 单元测试覆盖 catalog、CC Switch、history、cross-CLI、site。Router Core 状态机和 receipt 契约仍可继续扩大覆盖 |
| B2 | 部分通过 | Codex、Antigravity 真实请求通过。Gemini `0.74.1`（npm 最新版）个人 OAuth 停用边界及 3 条合规替代路径（`agy`、`GEMINI_API_KEY`、Cloud/Enterprise 项目）已在 `cross_cli.py` 与文档中闭环 |
| B3 | 部分通过 | 真实 Codex persistent Plan canary passed（`output/routefuse-persistent-plan-live-20261231.json`，模型名已脱敏）。API fallback 因外部 org 策略阻塞，自然恢复未通过验收 |
| B4 | 部分通过 | **根因已修**：`CLIProxyAPI 8.0.76` 无法越过 HTTP 200 SSE `credit_balance_exhausted`；升级 `8.1.43` + `oauth.providers.codex.stream-bootstrap-buffering: true` 后实测完整轮换全部 4 把真实 API Key 并回到 Plan 保留同线程上下文（`output/routefuse-api-4key-rotation-live-20261231.json`）。`api-4` 的 Codex API 续接当前受限于 OpenAI 月度 API Credits benefit 组织策略。`partial_output_no_retry` 实测通过 |
| B5 | 部分通过 | Plan → API（轮换到达 key-4）→ Plan 返回及同线程 marker 保留已通过；restore 与 writer lease 在 smoke 批次通过。跨 CLI 原生写入和 restore 明确关闭 |
| B6 | 部分通过 | Real Codex quality matrix 4/4 及多模态检查已有收据。跨 CLI 多模态和更广工具质量仍开放 |
| B7 | 部分通过 | 本地设置页已完成 EN / 简体中文双语切换并由 Ego Lite 截图目检；`site/og-image.png`（1200×630）与 3×2 卡片网格已完成目检；README 徽章、Demo GIF/1080p MP4 与 Roadmap/`help wanted` 已补齐。Developer ID 签名与公证仍受外部苹果凭据阻塞 |
| B8 | 部分通过 | `smoke_retry_boundary.py` 已覆盖 HTTP 429/401、4-key HTTP 200 SSE `credit_balance_exhausted` 轮换与 partial-output 防重放。10/10 smoke 批次在 `CLIProxyAPI 8.1.43` 上通过 |

## 6. 单个测试记录格式

每条记录使用唯一 `caseId`，至少包含以下字段。

```text
caseId
batch
threeDimensions
risk
scope
checkout
commit
macOS / architecture
CLI versions
model / provider / credential alias
realOrFixture
commands and UI steps
input summary
expected design behavior
observed events and output quality
screenshots
receipt paths
failure or warning
root cause
fix commit or file range
retest cases
result
remaining limitation
```

禁止只记录“命令退出 0”。必须保存最终输出、关键事件、provider 变化、截图或明确说明为什么没有截图。

## 7. 根因修复闭环

1. 先记录失败的真实链路和用户可见影响。
2. 判断问题属于设计、使用、实现、环境、上游协议或测试不足。
3. 找到唯一 owner 和最小根因，不在调用点添加旁路补丁。
4. 修复实现、文档、测试和 evidence schema 中的所有相关残留。
5. 先复跑原始失败 case，再复跑同模块、相邻模块和跨模块批次。
6. 对照 D1、D2、D3 重新判定，记录仍然未验证的边界。
7. 清理临时进程、缓存、fixture 和过时证据，更新 ledger。

## 8. 根因与复测记录

| Entry | Finding | Owner | Structural action | Retest | Result |
|---|---|---|---|---|---|
| RC-001 | 旧 E2E 计划混入已删除产品，并且 source audit 仍写 125 个文件 | documentation owner | 收敛为 RouteFuse-only 计划，统一当前计数为 133，删除重复 ledger | `rg`、文档交叉审阅、`git diff --check` | fixed |
| RC-002 | Codex 原生流将本机配置弃用诊断作为 error 归一化 | cross-CLI adapter owner | 保留 native severity，warning 不再伪装成 request failure | 42/42 unit tests、real `cross_cli_auto`、3 轮 soak | fixed. The environment warning remains visible |
| RC-003 | 真实 persistent Plan 证据只在 ignored `dist` 中，无法作为稳定记录引用 | evidence owner | 写入脱敏 R3 JSON 和 Markdown receipt | `output/routefuse-persistent-plan-live-20261231.*` | fixed |
| RC-004 | Gemini completed event 缺少 status 时可能被误判成功 | cross-CLI success owner | require explicit success status or response field | new unit regression plus real cross-CLI batch | fixed |
| RC-005 | Antigravity normalized payload 可带本机 cwd | cross-CLI event owner | redact home, workspace and temporary prefixes recursively before emission | new unit regression plus real `cross-run` | fixed |
| RC-006 | Engine disabled all credential retries, so a pre-output 429 could not reach the next source | engine retry owner | enable bounded request/credential retries while retaining CPA no-replay after streamed output | `tests/smoke_retry_boundary.py` pre-output and partial-output cases | fixed |
| RC-007 | `CLIProxyAPI 8.0.76` stopped at key 2 when OpenAI `/v1/responses?stream=true` emitted HTTP 200 SSE `credit_balance_exhausted` before output | engine version / config owner | upgrade `engine-release.json` to `8.1.43` with canonical `oauth.providers.codex.stream-bootstrap-buffering: true`; make `smoke_support.py` read version dynamically | `tests/smoke_retry_boundary.py` 4-key SSE case + real R3 4-key probe (`output/routefuse-api-4key-rotation-live-20261231.json`) | fixed |
| RC-008 | Gemini `auth` `nextAction` only cited Cloud/Enterprise project env vars | cross-CLI remediation owner | cover `GEMINI_API_KEY`, Cloud/Enterprise project, and Antigravity CLI (`agy`) for personal accounts | `test_auth_failure_receipt_has_client_specific_next_action` + `docs/ai-setup.md` | fixed |
| RC-009 | Public release blockers: stale GitHub handles, 404 SVG `og:image`, internal model codenames, duplicate CHANGELOG heading, unrelated project ref, and Chinese-only UI | release / UI owner | migrate to `FREGOLA-REX`, render `1200×630` `site/og-image.png`, update `docs/hero.svg` + `docs/demo.gif`, add EN/ZH toggle, harden `audit_source.py` | 42/42 unit tests, `node --check`, `audit_source.py --worktree` (135 files), Ego Lite visual checks | fixed |

## 9. 发布门槛

RouteFuse 只有在以下条件全部满足时才可以宣称达到本轮目标。

- 真实 Codex 路径、persistent、Plan/API/Plan、恢复和安全边界有 R3 证据。
- Antigravity 和 Gemini 的每项公开声明都有对应真实成功或明确拒绝证据。
- 自然额度、流中断、工具、多模态和长上下文的状态和限制如实记录。
- 安装、设置、restore、stop 和卸载经过 Ego Lite 真实用户路径复测。
- 所有失败项都完成根因修复或被明确归类为上游/环境阻塞，并有复测记录。
- 源码、测试、文档和临时产物完成四维清理。
- 只有在以上工程门槛通过后，才开始外部 GitHub Growth 发布。
