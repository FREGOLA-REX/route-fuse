# 统一推进目标与真实验收计划

日期：2026-12-30

## 持久目标

建立一个可长期维护的本地 Agent 能力平台。它让 Codex、Antigravity CLI、Gemini CLI 以及后续 CLI 通过同一个本地控制面工作，桌宠、手机控制面和检索能力都只读取这个控制面的事实。每项能力都必须有明确的所有者、版本、授权范围和可重建收据。

第一阶段的可验收目标不是把所有客户端都写成“已支持”。目标是先完成协议边界、只读发现、事件归一化和一条真实链路，再逐个增加可写适配器。任何跨 CLI 或 `persistent` 能力，在真实协议和真实模型测试前只标记为候选设计。

## 当前事实

- `codex-plan-router` 是 macOS Apple Silicon 的 Codex 路由插件。
- 当前路由核心依赖 CLIProxyAPI 8.0.76，采用 `fill-first`，没有请求级重试和跨凭据重试。
- CC Switch 仍然拥有账号、刷新凭据和 Codex 原生配置写入。路由插件只取得短时投影。
- Codex 适配器写 Codex `config.toml`。Antigravity 和 Gemini 已有 discovery 与 stream observation adapter，原生 CLI 配置写入和恢复仍关闭。
- 维护仓库的 bundled catalog 当前没有把任何模型的 `supported_reasoning_levels` 声明为 `persistent`。本机最新刷新目录已经为 `gpt-6.3-astra` 声明了该模式，并带有 `persistent_instructions`。此前没有把客户端模式投影到引擎校验边界的兼容层。
- 当前 beta3 Router 单元测试有 34 项通过，source audit 已覆盖 118 个源文件，历史记录有 Plan 到 Plan、Plan 到 API、Antigravity stream-json 和 Gemini CLI 协议探针。
- 历史验收没有覆盖自然耗尽、真实恢复回切、流中断安全重放、跨 CLI、多模态和工具协议。
- GitHub 仓库公开，产品品牌为 Plan Relay，仓库入口继续使用 `codex-plan-router`。Pages 已配置为 GitHub Actions，Google Search Console 当前已确认根 URL 收录。

## 架构目标

```text
Codex / Antigravity / Gemini / future CLI
                ↓
        Client Adapter Layer
                ↓
       Normalized Request + Capabilities
                ↓
         Local Router Core
   admission · health · route · cooldown
   persistence policy · receipts · redaction
                ↓
       Protocol Adapter Layer
 Responses · Chat · Gemini native · vendor
                ↓
 Credential lease owner and local provider
                ↓
   Event journal and evidence store
                ↓
 Pet renderer · mobile control · retrieval UI
```

Router Core 是唯一的路由决策者。客户端适配器只负责发现、配置读取、配置写入、恢复和事件订阅。桌宠只做展示和可见的请求授权。手机端只做控制和审批。检索索引只读取用户批准的 scope，并且每个结果保留来源和版本。

## `persistent` 的验收条件

Codex 的真实请求会把 `persistent` 表达为 `reasoning.effort="disabled"`，同时在 `developer` items 中携带 persistent instructions。`disabled` 不能被猜成 `max`、`ultra` 或其他 reasoning 等级。Router 的引擎 catalog 必须接受这个边界值，并保持客户端 instructions 原样传递。

兼容层只有在以下条件同时满足时才合并：

1. 适配层只对登记的客户端和协议版本生效。
2. `developer` items 的内容、顺序、附件和工具定义保持不变。
3. 映射值与目标协议的语义等价，并有文档和测试样本。
4. 未知值默认给出可操作错误，不静默改变请求语义。
5. 日志只记录适配器版本、字段路径、映射 reason code 和请求收据，不记录提示词、密钥或原始音频。
6. 跨凭据切换时重新建立会话上下文，不声称模型内部状态可以跨账号迁移。

当前本地 mock 两跳验证已经证明 Router 可以接受 `disabled` 并把 developer instructions 传到上游。真实上游模型请求、自然额度变化和跨账号恢复仍然单独验收。

## 产品阶段

### R0 观测与协议

- 固定 normalized request、capability matrix 和事件 schema。
- Codex、Antigravity 和 Gemini 先实现发现、协议能力和事件流观察。
- 记录进程、版本、传输方式、登录状态、额度错误和模型列表。
- 修复测试夹具的过期路径问题，让干净 checkout 可以明确启动或给出依赖缺失原因。

### R1 单一控制面

- Router Core 统一 admission、优先级、冷却、回切和收据。
- Codex adapter 使用现有配置所有权和 writer lease。
- Antigravity adapter 先完成 stream-json 收据，只有确认原生配置和恢复协议后才实现写入。
- Gemini adapter 使用官方 CLI 的 `stream-json` 协议，认证和项目配置仍由 Gemini CLI 拥有。OpenAI 兼容端点不能替代 Gemini 原生协议。

### R2 真实 failover

- Plan 到 Plan、Plan 到 API、API 到 Plan 回切。
- 自然额度耗尽、真实恢复、请求未开始输出时失败、流中途断开、工具调用失败、图像输入和长上下文。
- 每次测试都记录实际 credential/provider、模型、session、首 token、完成时间和上下文连续性边界。

### R3 Agent Habitat

- Gateway、事件 journal、桌宠渲染器、手机 PWA、检索索引。
- MCP、Skill、Connector 和 plugin bundle 都通过 manifest 和权限策略进入 Gateway。
- Computer broker 先做只读窗口观察，写入操作逐次授权。

### R4 合法 Interview Coach

- 只支持自有设备、练习、复盘和明确获准的辅助技术。
- 屏幕和麦克风采集有持续可见状态，默认不自动发送。
- 手机只接收加密的结构化上下文，原始音频和帧默认内存环形缓存并可删除。

## 分层测试门槛

### 模块级

- 请求归一化、字段保留、`persistent` 兼容规则和未知字段拒绝。
- 每个 CLI 的 discover/read/write/restore/health/diagnostics。
- 凭据租约、冷却、优先级、取消、超时、幂等和脱敏。
- 事件序号、重复、乱序、重启恢复和 journal 校验。
- 检索分片 hash、增量、删除、改名、scope 撤销和来源引用。
- Computer broker 的窗口 scope、审批、拒绝和撤销。

### 链路级

- Codex 真实请求经过 Plan、备用 Plan 和 API，使用同一 native thread 并记录上下文边界。
- Antigravity CLI 真实会话进入同一事件 schema，桌宠和手机状态与 CLI 收据一致。
- 模型请求中途断网，恢复后不重复工具副作用。
- Gateway 重启或 CLI 进程退出后，从 journal 恢复可恢复状态，并把未知副作用明确标出。
- MCP 未授权、超时、大响应和恶意参数被策略拒绝。
- 撤销文件 scope 后，旧向量和缓存不再召回。
- 过期手机批准和 nonce 不匹配的动作不执行。

### 真实用户 case

- LeetCode 数组、链表、动态规划和系统设计题的练习模式。
- 中英文交替语音、长句、停顿、追问、回声和背景噪声。
- 题目 OCR 不确定时，系统明确请求确认，不生成假装确定的答案。
- 额度耗尽、网络断开、手机锁屏、耳机切换、权限撤销和恢复。

### 证据标准

每个 case 至少保存测试 ID、环境版本、授权 scope、脱敏请求和响应收据、事件 journal 摘要、最终状态截图、失败根因、修复引用和复测结果。Mock 只用于协议边界和故障注入，真实模型、真实 CLI 和真实手机链路单独标注。

## 成功标准

- 每个事实只有一个写入者，桌宠和手机不维护第二套任务状态。
- 未授权的屏幕、剪贴板、麦克风、MCP 或网络访问被拒绝并留有收据。
- 真实 failover 的 provider 变化能由证据重建，测试不会把模拟失败写成真实额度耗尽。
- 发生错误时先修复根因，再以同一批测试和新增 corner case 复测。
- 发布文档只写已经通过真实验收的能力，候选架构和未覆盖项单独标注。
