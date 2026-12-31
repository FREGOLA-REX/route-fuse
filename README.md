<p align="center"><img src="docs/hero.svg" alt="RouteFuse — local AI CLI routing" width="880"></p>

<p align="center">
  <a href="https://github.com/FREGOLA-REX/route-fuse/actions/workflows/ci.yml"><img src="https://github.com/FREGOLA-REX/route-fuse/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/FREGOLA-REX/route-fuse/releases/latest"><img src="https://img.shields.io/github/v/release/FREGOLA-REX/route-fuse?include_prereleases&label=release&color=1f6feb" alt="Latest Release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-2ea043" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/platform-macOS%20Apple%20Silicon-17302a" alt="macOS Apple Silicon">
</p>

<p align="center"><a href="README.zh-CN.md">简体中文</a> · <a href="https://github.com/FREGOLA-REX/route-fuse/releases/latest">Download latest release</a> · <a href="https://fregola-rex.github.io/route-fuse/">Product site</a> · <a href="docs/verification.md">Verification</a> · <a href="docs/architecture.md">Architecture</a> · <a href="docs/roadmap.md">Roadmap</a></p>

# RouteFuse — Local AI CLI router with pre-output failover and no-replay protection

**Rotate your own authorized Codex Plan to paid official OpenAI API standby before the first token, and halt immediately (`partial_output_no_retry`) once output or a tool call starts so side effects never duplicate.**

RouteFuse pairs a zero-pip-dependency local Python control plane (stdlib + vendored `tomlkit`) with a local macOS companion bundle (`CLIProxyAPI` + patched CC Switch bridge, currently ad-hoc signed and not Apple-notarized) for Codex, Antigravity CLI, and Gemini CLI. For Codex, it links with [CC Switch](https://github.com/farion1231/cc-switch) (a local macOS credential manager) so CC Switch stays the sole owner of refresh tokens and native `config.toml` writes. Antigravity CLI and Gemini CLI run through their public headless `stream-json` protocols with normalized `router.cli.event.v1` event records and read-only native config boundaries. Intended for authorized personal/organizational Plan + official API standby within your own policy boundary — see [use cases & ToS boundaries](docs/use-cases.md#boundaries).

> **Public beta · macOS · Apple Silicon · Bilingual UI (EN / 简体中文)**

<p align="center"><img src="docs/demo.gif" alt="RouteFuse CLI discovery, safe cross-CLI failover, partial_output_no_retry, and bilingual local settings UI" width="840"></p>

## Current support

| Client | Verified path | Configuration owner |
| --- | --- | --- |
| Codex | Subscription-first routing, API standby, SSE bootstrap quota rotation (`CLIProxyAPI 8.1.43` — loopback & live rotation verified; live API completion subject to org policy, see [verification](docs/verification.md)), `persistent` compatibility, history recovery, multimodal input, and real interruption safety | CC Switch and RouteFuse |
| Antigravity CLI | Version discovery, real `stream-json` execution adapter, and in-memory failover target | Antigravity CLI |
| Gemini CLI | Version discovery, native `stream-json` adapter, and explicit auth-boundary remediation (`agy`, `GEMINI_API_KEY`, or Cloud/Enterprise project) | Gemini CLI |

The cross-CLI adapters execute through each client's public headless protocol. Native login, project access, model availability, and tool permission prompts stay owned by each CLI. A client becomes eligible for automatic route writes only after its write and restore receipts pass the acceptance gates in [verification](docs/verification.md).

## Why RouteFuse

| Feature | What it does |
| --- | --- |
| CC Switch integration | Reuses your authorized Codex sign-in and official OpenAI API standby provider already configured in CC Switch. Changes sync automatically within ~5 seconds. |
| Subscription-first routing | Prefers your active authorized Plan credential and falls back to paid official API standby, rotating across HTTP `401`/`429` and buffered HTTP 200 SSE `credit_balance_exhausted` / `insufficient_quota` failures before output starts. |
| `partial_output_no_retry` | Once model text or a tool event is emitted, failed attempts stop immediately instead of replaying output or duplicating tool side effects. |
| Conversation continuity | Keeps one stable connection provider and brings existing conversations into one backed-up local history group. |
| Cross-CLI execution | Discovers Codex, Antigravity CLI, and Gemini CLI, normalizes headless stream events, and runs one-shot in-memory failover without copying credentials. |
| Local credential ownership | CC Switch manages sign-ins and refresh tokens. The authenticated loopback bridge issues short-lived access-only leases. |
| Bilingual local UI | Instant **EN / 简体中文** toggle in the local settings page, auto-detecting browser language with zero external CDN dependencies. |
| Restore and recovery | Restores the pre-activation connection and original official history grouping while preserving new messages and unrelated settings. |

## Built for

- **Developers using Codex with a Plan and API standby** who want to keep working without repeatedly editing connection settings.
- **Existing CC Switch users** who want their account setup to drive Codex routing and model selection directly.
- **Teams distributing a consistent local setup** while every developer keeps authorized credentials and conversation history on their own Mac.

See [use cases](docs/use-cases.md) for deployment boundaries and supported workflows.

## Get started

### Requirements

| Component | Requirement |
| --- | --- |
| Mac | Apple Silicon, macOS 12 or later |
| Python | 3.9 or later |
| Codex | Client with Codex CLI 0.167 or later |
| Antigravity CLI | Optional, `agy` 1.6.5 or later with `stream-json` support |
| Gemini CLI | Optional, `--output-format stream-json` (for personal Google accounts, Google deprecated standalone OAuth — use `agy`, `GEMINI_API_KEY`, or a Google Cloud/Enterprise project) |
| Network | Access to the engine and model-catalog download sources |

The companion is ad-hoc signed and is not Apple-notarized; first launch may require manual approval in macOS **Privacy & Security**.

### Install

1. Download the **macOS share ZIP** from the [latest GitHub Release](https://github.com/FREGOLA-REX/route-fuse/releases/latest).
2. Save your edits and quit the running CC Switch once.
3. Extract the archive and open **Install.command** or **安装.command**.
4. Inspect available CLI adapters (using the installed plugin script path; if running from a `git clone` checkout instead of the ZIP installer, use `plugin/scripts/router.py`):
   ```sh
   ROUTER="$HOME/.local/share/route-fuse/marketplace/plugins/route-fuse/scripts/router.py"
   python3 "$ROUTER" clients
   ```
   Output includes a non-secret native-auth readiness hint (`credential_present_unverified` and `native_state_present_unverified` still require a real short request before the CLI is treated as verified).
5. Try a real headless request or in-memory failover without editing native CLI configs:
   ```sh
   python3 "$ROUTER" cross-run antigravity-cli --print "Reply exactly OK" --output-format stream-json
   python3 "$ROUTER" cross-auto-run "Reply exactly OK"
   ```
6. Prepare the service and activate the current verified Codex model:
   ```sh
   python3 "$ROUTER" setup --source cc-switch --auto
   ```
   If the current model is not yet in the verified catalog, setup stops before altering your route and opens the local settings page for an explicit choice.
7. Fully quit and reopen Codex to load the model catalog (or restart the IDE window).

Keep CC Switch's Codex connection mode on **Direct**. Manage your sign-in, API standby key, and reauthentication in CC Switch. The smaller plugin ZIP is intended for an existing companion installation.

## Everyday use

```sh
ROUTER="$HOME/.local/share/route-fuse/marketplace/plugins/route-fuse/scripts/router.py"
python3 "$ROUTER" status
python3 "$ROUTER" clients
python3 "$ROUTER" setup --source cc-switch --auto
python3 "$ROUTER" settings
python3 "$ROUTER" restore --history
python3 "$ROUTER" stop
```

From a local source checkout, substitute `plugin/scripts/router.py`. Always run `restore --history` before stopping or uninstalling the background service.

API standby is billed by OpenAI, and organizations enrolled in the monthly ChatGPT API Credits benefit may require an owner opt-out before Codex API usage is permitted. See [use cases](docs/use-cases.md#boundaries) for policy and routing boundaries.

## Roadmap

- [x] CC Switch access-only lease bridge & delegated config writer
- [x] Subscription-first routing with buffered SSE quota rotation (`CLIProxyAPI 8.1.43`)
- [x] Cross-CLI discovery, `router.cli.event.v1` normalization & `partial_output_no_retry`
- [x] Bilingual EN / 简体中文 local settings UI
- [ ] **`help wanted`** Natural quota depletion & reset recovery telemetry across providers
- [ ] **`help wanted`** Signed write/restore adapters for Antigravity CLI & Gemini CLI once stable public protocols land
- [ ] **`help wanted`** Intel macOS companion build & Linux feasibility RFC
- [ ] Developer ID signing & Apple notarization (awaiting Apple credentials)
- [ ] Per-account/project allowlists & opt-in API spending controls

See the full checklist in [docs/roadmap.md](docs/roadmap.md).

## Contributing & `help wanted`

PRs, reproducible bug reports, and cross-CLI adapter specs are welcome! Good places to jump in:

- Verify RouteFuse on clean macOS machines or additional CLI versions and attach redacted receipts.
- Contribute unit tests and adversarial stream fixtures under `tests/`.
- Help design explicit per-project credential allowlists and API budget warnings.
- Report UX rough edges in the bilingual local settings UI (`plugin/scripts/ui/`).

Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a PR — all changes must pass unit tests, `node --check plugin/scripts/ui/app.js`, `python3 scripts/audit_source.py`, and keep credentials/private paths out of tracked files.

## Related Local-First Projects

- [**Keelbay**](https://github.com/FREGOLA-REX/keelbay) — Local-first multi-agent coding workbench for Codex, Claude Code, and Antigravity with isolated Git worktrees, exact-byte SHA-256 blind review, and governed SQLite memory (AGPL-3.0).
- [**RAQS**](https://github.com/FREGOLA-REX/RAQS) — Local-first quantitative research studio with bitemporal PIT replay, Qlib ↔ Backtrader Cerebro parity (`2.3e-8`), and 9-layer OS sandboxing (AGPL-3.0).

## Documentation

- [Architecture](docs/architecture.md) · [Cross-CLI architecture (ZH)](docs/cross-cli-architecture.md)
- [AI setup guide (ZH)](docs/ai-setup.md) · [Use cases & boundaries (EN/ZH)](docs/use-cases.md)
- [Compatibility & verification](docs/verification.md) · [Convergence ledger (ZH)](docs/convergence-ledger.md)
- [Product site](https://fregola-rex.github.io/route-fuse/) · [Why RouteFuse exists](https://fregola-rex.github.io/route-fuse/why-route-fuse.html)
- [Security](SECURITY.md) · [Changelog](CHANGELOG.md)

## License and acknowledgments

MIT License ([LICENSE](LICENSE)). Built on [CC Switch](https://github.com/farion1231/cc-switch), [CLIProxyAPI](https://github.com/router-for-me/CLIProxyAPI), and TOMLKit; see [third-party notices](THIRD_PARTY_NOTICES.md). RouteFuse is an independent community project, unaffiliated with OpenAI, Google, or upstream maintainers.
