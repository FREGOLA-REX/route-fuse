<p align="center"><img src="docs/hero.svg" alt="RouteFuse — 本机 AI CLI 路由" width="880"></p>

<p align="center">
  <a href="https://github.com/FREGOLA-REX/route-fuse/actions/workflows/ci.yml"><img src="https://github.com/FREGOLA-REX/route-fuse/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/FREGOLA-REX/route-fuse/releases/latest"><img src="https://img.shields.io/github/v/release/FREGOLA-REX/route-fuse?include_prereleases&label=release&color=1f6feb" alt="Latest Release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-2ea043" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/platform-macOS%20Apple%20Silicon-17302a" alt="macOS Apple Silicon">
</p>

<p align="center"><a href="README.md">English</a> · <a href="https://github.com/FREGOLA-REX/route-fuse/releases/latest">下载最新 Release</a> · <a href="https://fregola-rex.github.io/route-fuse/">产品主页</a> · <a href="docs/ai-setup.md">AI 操作说明</a> · <a href="docs/architecture.md">架构设计</a> · <a href="docs/roadmap.md">路线图</a></p>

# RouteFuse — macOS 本地 AI CLI 路由与防重放故障切换

**首字节输出前安全切换备用通道（自有授权 Codex Plan → 付费官方 OpenAI API 备用），一旦吐字或触发工具调用立刻熔断（`partial_output_no_retry`）防重复副作用。**

RouteFuse 将零 pip 依赖的本地 Python 控制面（标准库 + 内置 `tomlkit`）与 macOS 本地配套代理组件（`CLIProxyAPI` + CC Switch 桥接，目前为本地 ad-hoc 签名、未经 Apple 公证）组合在一起，支持 Codex、Antigravity CLI 与 Gemini CLI。Codex 联动 [CC Switch](https://github.com/farion1231/cc-switch)（macOS 本地凭据管理工具），由 CC Switch 继续独占刷新令牌与原生 `config.toml` 写入权；Antigravity CLI 与 Gemini CLI 通过各自公开的 headless `stream-json` 协议执行并输出统一 `router.cli.event.v1` 事件记录。仅限自有授权 Plan 与官方 API 备用合规使用，详见 [使用场景与边界](docs/use-cases.md#boundaries)。

> **公开测试版（Public Beta）· macOS · Apple Silicon · 中英双语设置页（EN / 简体中文）**

<p align="center"><img src="docs/demo.gif" alt="RouteFuse CLI 发现、安全跨 CLI 切换、partial_output_no_retry 与双语设置页演示" width="840"></p>

## 当前支持范围

| 客户端 | 已验证链路 | 配置所有者 |
| --- | --- | --- |
| Codex | 订阅优先路由、API 备用、SSE 首字节前配额轮换（`CLIProxyAPI 8.1.43`，回环与真机轮换均已验证；真实 API 续跑受组织策略约束，见 [验证说明](docs/verification.md)）、`persistent` 兼容、历史恢复、多模态与中断防重放 | CC Switch 与 RouteFuse |
| Antigravity CLI | 版本发现、真实 `stream-json` 执行适配器与内存级切换目标 | Antigravity CLI |
| Gemini CLI | 版本发现、原生 `stream-json` 适配器及明确认证边界指引（`agy`、`GEMINI_API_KEY` 或 Cloud/Enterprise 项目） | Gemini CLI |

跨 CLI 适配器仅调用各客户端公开的 headless 协议。原生登录、项目权限、模型可用性和工具授权仍由各 CLI 自己管理。只有写入与恢复验证记录通过 [验证说明](docs/verification.md) 的门禁后，客户端才会开放自动路由写入。

## 核心功能

| 功能 | 说明 |
| --- | --- |
| CC Switch 自动联动 | 复用 CC Switch 中已有的自有授权 Codex 登录与官方 OpenAI API 备用配置，变化约 5 秒自动同步。 |
| 订阅优先与 SSE 轮换 | 优先使用自有授权 Plan，不可用时切换付费官方 API 备用；在首字节输出前可正确轮换 HTTP `401`/`429` 及 HTTP 200 SSE `credit_balance_exhausted` / `insufficient_quota`。 |
| `partial_output_no_retry` | 一旦模型已输出文本或触发工具事件，失败立即中止，不会跨账号重放或制造重复副作用。 |
| 连续的会话体验 | 保持稳定连接配置，将已有官方对话备份后统一到本机 `custom` 分组。 |
| 跨 CLI 执行 | 发现 Codex、Antigravity CLI 与 Gemini CLI，归一化流事件并支持单次内存级切换，不复制凭据。 |
| 本机凭据所有权 | CC Switch 持有登录与刷新令牌，本地 `127.0.0.1` 认证桥接仅下发短期访问凭据（access-only lease）。 |
| 中英双语设置页 | 内置 **EN / 简体中文** 实时切换，自动跟随浏览器语言，零外部 CDN 依赖。 |
| 配置恢复 | 恢复接管前连接和原官方会话分组，保留新消息与其他无关设置。 |

## 适用场景

- **同时使用 Codex Plan 与 API 备用的开发者**：自动接续工作，无需反复手改连接配置。
- **已有 CC Switch 用户**：复用现有账号管理，直接驱动 Codex 路由与模型选择。
- **需要统一安装流程的团队**：分发同一安装包，每位开发者在自己 Mac 独立保管凭据与历史。

完整边界说明见 [使用场景说明](docs/use-cases.md)。

## 快速开始

### 环境要求

| 组件 | 要求 |
| --- | --- |
| Mac | Apple Silicon，macOS 12 或更新版本 |
| Python | 3.9 或更新版本 |
| Codex | 客户端包含 Codex CLI 0.167 或更新版本 |
| Antigravity CLI | 可选，支持 `stream-json` 的 `agy` 1.6.5+ |
| Gemini CLI | 可选，支持 `--output-format stream-json`（个人 Google 账号的独立 OAuth 已由上游停用，请改用 `agy`、`GEMINI_API_KEY` 或 Google Cloud/Enterprise 项目） |
| 网络 | 能够访问引擎与模型目录下载源 |

配套代理组件采用 ad-hoc 签名，尚未完成 Apple 公证；首次运行可能需要在 macOS **隐私与安全性**中手动允许。

### 安装步骤

1. 在[最新 GitHub Release](https://github.com/FREGOLA-REX/route-fuse/releases/latest)下载 macOS **share.zip 完整安装包**。
2. 保存编辑并退出正在运行的 CC Switch 一次。
3. 解压后打开 **安装.command** 或 **Install.command**。
4. 查看已发现的 CLI 适配器（使用安装后的脚本路径；若从源码仓库 `git clone` 调试，可改用 `plugin/scripts/router.py`）：
   ```sh
   ROUTER="$HOME/.local/share/route-fuse/marketplace/plugins/route-fuse/scripts/router.py"
   python3 "$ROUTER" clients
   ```
   输出仅包含不含密钥的原生登录状态提示（显示 `credential_present_unverified` 或 `native_state_present_unverified` 时，仍需发一次真实短请求确认可用）。
5. 不改动原生 CLI 配置，直接试跑单次请求或内存级切换：
   ```sh
   python3 "$ROUTER" cross-run antigravity-cli --print "Reply exactly OK" --output-format stream-json
   python3 "$ROUTER" cross-auto-run "Reply exactly OK"
   ```
6. 准备服务并以当前已验证 Codex 模型自动激活：
   ```sh
   python3 "$ROUTER" setup --source cc-switch --auto
   ```
   如果当前模型不在已验证目录中，会在改路由前停止并打开设置页由你明确选择。
7. 完全退出并重新打开 Codex（IDE 扩展请重启编辑器窗口）。

请保持 CC Switch 的 Codex 连接模式为 **Direct / 直连**。登录、API 备用 Key 与重新认证统一在 CC Switch 中操作。较小的插件 ZIP 仅适用于已安装配套代理组件的环境。

## 日常使用与恢复

```sh
ROUTER="$HOME/.local/share/route-fuse/marketplace/plugins/route-fuse/scripts/router.py"
python3 "$ROUTER" status
python3 "$ROUTER" clients
python3 "$ROUTER" setup --source cc-switch --auto
python3 "$ROUTER" settings
python3 "$ROUTER" restore --history
python3 "$ROUTER" stop
```

从源码仓库直接调试时，将路径替换为 `plugin/scripts/router.py`。停止或卸载后台服务前务必先执行 `restore --history`。

API 备用通道由 OpenAI 按用量计费；参与 ChatGPT 月度 API Credits 权益的组织可能需由管理员关闭该权益后才可用于 Codex API 请求。具体边界见 [使用场景说明](docs/use-cases.md#boundaries)。

## 路线图

- [x] CC Switch 短期访问凭据桥接与安全代理写入配置
- [x] 订阅优先与 SSE 首字节前配额轮换（`CLIProxyAPI 8.1.43`）
- [x] 跨 CLI 发现、`router.cli.event.v1` 归一化与 `partial_output_no_retry`
- [x] 中英双语本地设置页（EN / 简体中文）
- [ ] **`help wanted`** 自然额度耗尽与重置恢复的真实观测数据
- [ ] **`help wanted`** 当 Antigravity CLI / Gemini CLI 提供稳定公开协议时补齐可恢复的写入适配器
- [ ] **`help wanted`** Intel macOS 配套代理组件与 Linux 可行性 RFC
- [ ] Developer ID 签名与 Apple 公证（待苹果开发者凭据到位）
- [ ] 按账号/项目的白名单与可选 API 预算控制

完整清单见 [docs/roadmap.md](docs/roadmap.md)。

## 欢迎贡献（PR / `help wanted`）

欢迎提交 PR、可复现 Issue 和跨 CLI 适配器方案！你可以从这些方向切入：

- 在全新 macOS 机器或更多 CLI 版本上验证并提交脱敏验证记录；
- 为 `tests/` 补充单元测试和对抗式流式故障夹具；
- 参与按项目凭据白名单与 API 预算提示的设计；
- 反馈双语设置页（`plugin/scripts/ui/`）的体验问题。

提交前请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)，确保通过单测、`node --check plugin/scripts/ui/app.js` 和 `python3 scripts/audit_source.py`，严禁提交任何凭据或本机私密路径。

## 同系列本地优先开源项目

- [**Keelbay**](https://github.com/FREGOLA-REX/keelbay) —— 本地多编程 Agent 协作工作台：为 Codex、Claude Code 与 Antigravity 提供隔离 Git Worktree、精确字节 SHA-256 独立盲审与受控本地记忆（AGPL-3.0）。
- [**RAQS**](https://github.com/FREGOLA-REX/RAQS) —— 本地优先的量化研究工作室：双时态 PIT 逐日因果回放、Qlib ↔ Backtrader Cerebro 复算一致性（`2.3e-8`）与 9 层 OS 沙箱（AGPL-3.0）。

## 文档索引

- [架构设计](docs/architecture.md) · [跨 CLI 架构](docs/cross-cli-architecture.md)
- [AI 操作说明](docs/ai-setup.md) · [使用场景与边界](docs/use-cases.md)
- [兼容性与验证说明](docs/verification.md) · [收敛台账](docs/convergence-ledger.md)
- [产品主页](https://fregola-rex.github.io/route-fuse/) · [架构故事](https://fregola-rex.github.io/route-fuse/why-route-fuse.html)
- [安全说明](SECURITY.md) · [更新日志](CHANGELOG.md)

## 许可证与致谢

本项目代码采用 [MIT 许可证](LICENSE)，基于 [CC Switch](https://github.com/farion1231/cc-switch)、[CLIProxyAPI](https://github.com/router-for-me/CLIProxyAPI) 和 TOMLKit 构建；详见 [第三方声明](THIRD_PARTY_NOTICES.md)。RouteFuse 由社区独立维护，与 OpenAI、Google 及上游维护者无隶属或官方背书关系。
