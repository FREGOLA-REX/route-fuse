# Codex Plan Router 跨 CLI 架构候选

## 现状

当前项目的核心链路是 Codex → 本地 CLIProxyAPI → Plan 或 API。CC Switch 管理账号和刷新凭据，插件取得短时 access lease，Codex adapter 写入 `config.toml`。这套边界清楚，适合保留为第一个 adapter。

Antigravity CLI 和 Gemini CLI 不能通过复制 `codex.py` 增加。它们可能使用不同的配置文件、会话协议、模型能力和后台进程。每个新客户端都必须先声明配置所有权、传输方式、会话恢复语义和可观测证据。

## 统一契约

```text
ClientAdapter
  discover() -> ClientIdentity + Capabilities
  read_state() -> OwnedState
  write_route(RouteProjection) -> WriteReceipt
  restore(WriteReceipt) -> RestoreReceipt
  health() -> HealthState
  subscribe() -> NormalizedEvent stream

RouterCore
  admit(NormalizedRequest)
  choose(RouteCandidates)
  record(RouteReceipt)
  recover(FailureContext)

ProtocolAdapter
  normalize_request()
  preserve_developer_items()
  map_persistence()
  normalize_stream()
  normalize_error()
```

`ClientAdapter` 不决定路由。`RouterCore` 不写客户端私有配置。`ProtocolAdapter` 不拥有凭据。每个动作都带 adapter version、client version、protocol version 和 evidence id。

当前代码中的 `cpr.cross_cli` 由 discovery owner 发现 `agy` 和 `gemini`，并将它们的公开 headless JSONL 事件归一化为 `router.cli.event.v1`。适配器明确拒绝原生路由写入和恢复，阻止在真实配置、恢复和权限验收前误开路由写入。Antigravity 和 Gemini 的发现与流观察已经接入，原生路由切换仍需独立的写入和恢复收据。

`cross-auto-run` 复用这个唯一 owner 做单次内存级跨 CLI 尝试。它默认按 Codex、Antigravity CLI、Gemini CLI 顺序执行，失败时输出带客户端和失败原因的 `attempt_failed` 收据，成功时输出 `auto_completed` 并停止。它不持久化候选状态，不写入客户端私有配置，不复制凭据。Codex 自动尝试使用 `codex exec --json` 的只读沙箱，Gemini 和 Antigravity 继续由各自原生 CLI 管理登录和权限。

## 归一化请求

```json
{
  "schema": "router.request.v1",
  "requestId": "uuid",
  "client": {"id": "codex", "version": "..."},
  "session": {"id": "...", "continuation": true},
  "model": "...",
  "developerItems": [{"type": "text", "text": "..."}],
  "input": [{"type": "text", "text": "..."}],
  "tools": [],
  "attachments": [],
  "persistence": {"requested": "persistent", "raw": "..."},
  "capabilitiesRequired": ["responses", "streaming"],
  "dataScope": "local-approved"
}
```

归一化只增加明确的结构化字段，不把未知字段隐式降级。开发者指令必须以独立序列保留，避免被拼接到普通用户输入后改变优先级。

## `persistent` 兼容层

Codex 的真实请求会把 `persistent` 表达为 `reasoning.effort="disabled"`，同时在 `developer` items 中携带 persistent instructions。Router 需要把 `disabled` 加入该模型的引擎允许级别，并保持 developer items 原样传递。它不能被猜成 `max`、`ultra` 或其他 reasoning 等级。

如果目标协议真正支持持久会话，就映射到会话字段并保留开发者 items。如果目标协议只支持 reasoning effort，产品必须先明确同意语义变化，才能提供显式配置项。默认行为不能静默把持久性变成推理强度。

## 自动切换状态机

```text
eligible → leased → request_started → streaming → completed
                         │                 │
                         │                 └→ stream_interrupted
                         └→ rejected_before_output

rejected_before_output → cooldown candidate → next candidate
stream_interrupted      → unknown side effect → user-visible recovery
completed               → receipt persisted
```

在首 token 之前失败，可以尝试下一个候选，并携带可证明可重放的输入。已经开始输出或执行工具后失败，不自动重放可能产生副作用的请求。回切到首选 Plan 需要真实健康和新请求收据，不以冷却计时器单独证明。

## 真实验证顺序

1. 在 Codex adapter 上重跑已知 Plan 到 Plan 和 Plan 到 API 证据。
2. 记录自然耗尽和恢复前后的 provider receipts。
3. 注入首 token 前 429、首 token 后断流、工具调用中断和图像请求。
4. 验证同一 thread 的用户上下文可到达备用 provider，但不声称内部加密推理状态可迁移。
5. 发现 Antigravity 和 Gemini 的版本与事件流。登录状态仍由原生 CLI 持有，Router 不复制认证文件。
6. 通过真实 CLI 会话确认写入、恢复、工具调用和失败恢复事件后，再开启路由写入。
