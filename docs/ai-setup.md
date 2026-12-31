# AI 操作说明

这份说明给本机 Agent、Codex、Gemini CLI 和 Antigravity CLI 使用。目标是让 Agent 通过一个明确的控制面完成发现、安装、配置、验证和恢复，不让不同客户端各自修改同一份状态。

## 唯一入口

在源码目录使用：

```sh
python3 plugin/scripts/router.py clients
python3 plugin/scripts/router.py setup --source cc-switch --auto
python3 plugin/scripts/router.py status
```

发现完成后可以直接通过公开 headless 协议运行一次跨 CLI 请求，命令不要求 Router 先写入原生 CLI 配置：

```sh
python3 plugin/scripts/router.py cross-run antigravity-cli \
  --print "Reply exactly OK. Do not use tools." \
  --output-format stream-json

# Gemini CLI 使用它自己的 --prompt 参数
python3 plugin/scripts/router.py cross-run gemini-cli \
  --prompt "Reply exactly OK. Do not use tools." \
  --output-format stream-json --skip-trust

# 按 Codex → Antigravity CLI → Gemini CLI 顺序尝试一次请求
python3 plugin/scripts/router.py cross-auto-run "Reply exactly OK. Do not use tools."
```

`cross-auto-run` 是单次请求的内存级编排。它保留每次尝试的客户端、退出码、事件类型和失败原因，成功后停止。它不写 Gemini 或 Antigravity 的原生配置，不复制认证文件，也不建立第二个调度状态库。Codex 使用只读沙箱执行。已经产生输出或工具副作用后的断流不会被静默重放。

已安装版本把 `plugin/scripts/router.py` 换成安装目录中的 `scripts/router.py`。`clients` 只输出版本、可用能力和验证状态，不输出令牌、请求体或账号内容。

## Agent 的执行顺序

1. 先运行 `clients`，读取每个客户端的 `canDiscover`、`canReadState`、`canWriteRoute`、`canRestore`、`canStream` 和 `auth.status`。`auth.status` 只表示本机原生凭据文件或客户端状态是否存在，`credential_present_unverified` 与 `native_state_present_unverified` 都必须再经过一次真实短请求验证，不能当作登录成功。
2. 只对 `canWriteRoute=true` 且 `verification.status=accepted` 的客户端执行自动配置。
3. 对 `canWriteRoute=false` 的客户端只报告发现结果和缺失的验收项，不猜测私有配置文件，也不写入未确认的路径。
4. 运行 `setup --auto`。它复用本机已经授权的 CC Switch 账号，准备本地引擎和服务。它不会复制 Codex、CC Switch、Gemini 或 Antigravity 的刷新令牌。
5. 自动激活只使用当前 Codex 模型。当前模型不在已验证目录时，停止并要求用户在本机设置页选择模型，不得静默替换模型。
6. 激活后运行 `status`，再用真实 CLI 发出短请求。测试必须保存命令、版本、返回码、事件摘要和截图或等价的界面证据。
7. 停止或卸载前先运行 `restore --history`。恢复失败时保留现有配置并报告冲突，不覆盖其他工具刚写入的内容。

`clients` 已经是跨 CLI 的自动配置前置检查。它不会读取 OAuth token、API key 或系统钥匙串，也不会替用户完成 Google 登录。对于 `auth.status=native_login_required`，Agent 应调用对应客户端的原生登录流程并等待用户在客户端界面完成授权。授权完成后重新运行 `clients`，再用 `cross-auto-run` 做真实短请求验证。这样首次配置只需要用户完成一次原生授权，版本发现、能力判断、请求编排和验证收据都由 Router 自动完成。

## Gemini CLI 和 Antigravity CLI

这两个 CLI 保留自己的登录状态和原生配置。Router 的适配器只通过 CLI 的公开非交互协议执行请求和归一化事件。Gemini CLI 使用 `--prompt ... --output-format stream-json`，Antigravity CLI 使用 `--print ... --output-format stream-json`。会话 ID、模型、工具事件和错误都带上原客户端标识后进入统一收据。

个人账号、企业账号、API Key 和项目权限由各 CLI 自己管理。遇到认证错误时，Agent 应引导用户在对应 CLI 的登录流程中完成授权，不能把凭据粘贴到对话、配置提交或日志中。当前 Gemini CLI 0.74.1（npm 最新版）的个人账号 headless 请求会由原生 CLI 返回 Gemini Code Assist 个人账号已停止支持的错误（`UNSUPPORTED_CLIENT`）。此时可通过以下任一合规方式继续：
1. 为个人 Google 账号改用 **Antigravity CLI（`agy`）**；
2. 设置付费的 **`GEMINI_API_KEY`** 环境变量；
3. 使用受支持的 Google Cloud 或 Enterprise 项目，并设置 **`GOOGLE_CLOUD_PROJECT`** 或 **`GOOGLE_CLOUD_PROJECT_ID`** 后重新完成 Gemini 原生登录。

RouteFuse 将其记录为 `auth` 失败并继续尝试下一个候选，不把它误报成模型成功。失败 receipt 的 `nextAction` 会保留这条可执行指引。

## `persistent` 语义

Codex 的客户端字段在 Router 边界映射为引擎接受的 `reasoning.effort="disabled"`，同时原样保留 persistent 的开发者指令。这个映射只属于 Codex 协议兼容层。Gemini CLI 和 Antigravity CLI 没有经过同样语义验收前，Agent 不得把它们的字段静默改成 Codex 的值。

## 失败处理

- 发现失败时保留原配置并记录版本与返回码。
- 首个输出前失败，可以由 Router 按候选收据重试。
- 已经输出、执行工具或产生外部副作用后断流，不自动重放。先显示恢复状态，再由用户决定继续。
- API 配额、登录失效、客户端未激活和协议不兼容是不同状态，必须从 `status` 和真实收据分别判断。
- 请求开始前的 401/429 可以在有界 credential 预算内尝试下一个来源。已经输出或执行工具后的请求不会重放。

## 禁止事项

- 不读取或打印 `oauth_creds.json`、`access.json`、原生配置中的令牌、请求体和上游响应头。
- 不把模拟配额错误描述为真实配额耗尽。
- 不为了通过测试而跳过客户端的原生授权和安全确认。
- 不绕过 GitHub 保护、签名校验、恢复冲突或用户的明确权限边界。
