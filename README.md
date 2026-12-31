<p align="center"><img src="docs/hero.svg" alt="RouteFuse — local AI CLI routing" width="860"></p>

<p align="center"><a href="README.zh-CN.md">简体中文</a> · <a href="https://github.com/yyfmi-dot/route-fuse/releases/latest">Download beta6</a> · <a href="docs/ai-setup.md">AI setup guide</a> · <a href="docs/architecture.md">Architecture</a> · <a href="docs/roadmap.md">Roadmap</a></p>

# RouteFuse — Local AI CLI router and automatic failover for macOS

**Local AI CLI routing and automatic failover for Codex, Gemini CLI and Antigravity CLI on macOS.**

RouteFuse is a local macOS control plane for AI CLI routing. It connects local AI CLIs through one macOS control plane. Codex uses the CC Switch companion and the subscription-first router. Gemini CLI and Antigravity CLI use their native non-interactive stream protocols and keep their own authentication and client configuration. Every adapter reports version, session, model, tool events and recovery receipts through the same local interface.

> **Public beta6 · macOS · Apple Silicon**

## Current support

| Client | Verified path | Configuration owner |
| --- | --- | --- |
| Codex | Subscription-first routing, API standby, persistent compatibility, history recovery and real Plan canary | CC Switch and RouteFuse |
| Antigravity CLI | Version discovery and real `stream-json` execution adapter | Antigravity CLI |
| Gemini CLI | Version discovery and native `stream-json` execution adapter | Gemini CLI |

The cross-CLI adapters execute through the clients' public headless protocols. Native login, project access, model availability and tool permission prompts remain owned by each CLI. A client is eligible for automatic route writes only after its write and restore receipts pass the acceptance gates in [verification](docs/verification.md).

## Features

| Feature | What it does |
| --- | --- |
| CC Switch integration | Reuses valid Codex sign-ins and official OpenAI API providers already configured in CC Switch. Account changes sync automatically. |
| Subscription-first routing | Prefers eligible Plan credentials, tries another available Plan when needed, and uses an API key as standby. |
| Your choice of model | Inherits your current default and makes supported models available in Codex. Credential switching preserves the requested model. |
| Conversation continuity | Keeps a stable connection provider and brings existing conversations into one local history group, with backups before migration. |
| Cross-CLI execution | Discovers Codex, Antigravity CLI and Gemini CLI, normalizes their headless stream events, and supports one-shot in-memory failover without copying credentials. |
| Local credential management | CC Switch manages sign-ins and refresh credentials. The authenticated local bridge provides short-lived access leases to the router. |
| Restore and recovery | Restores the previous connection and original history grouping while preserving new messages and unrelated settings. |
| AI operator guide | Gives an Agent a single discovery, setup, verification and restore sequence through [docs/ai-setup.md](docs/ai-setup.md). |

## Built for

- **Developers using Codex with a Plan and API standby** who want to continue working without repeatedly changing connection settings.
- **Existing CC Switch users** who want their account setup to work directly with Codex routing and model selection.
- **Teams distributing a consistent local setup** while each developer keeps authorized credentials and conversation data on their own Mac.

See [use cases](docs/use-cases.md) for deployment boundaries and supported workflows.

## Get started

### Requirements

| Component | Requirement |
| --- | --- |
| Mac | Apple Silicon, macOS 12 or later |
| Python | 3.9 or later |
| Codex | A client with Codex CLI 0.167 or later |
| Gemini CLI | Optional, a version with `--output-format stream-json` |
| Antigravity CLI | Optional, `agy` 1.6.5 or later with `stream-json` support |
| Network | Access to the engine and model-catalog download sources |

The settings page currently uses Chinese. The companion is ad-hoc signed and is not Apple-notarized; first launch may require manual approval in macOS **Privacy & Security**.

### Install

1. Download the **macOS share ZIP** from the [latest beta6 Release](https://github.com/yyfmi-dot/route-fuse/releases/latest).
2. Save your edits and quit the running CC Switch once.
3. Extract the archive and open **Install.command** or **安装.command**.
4. Run `python3 plugin/scripts/router.py clients` to inspect available CLI adapters. The output includes a non-secret native-auth readiness hint. `credential_present_unverified` and `native_state_present_unverified` still require a real short request before the CLI is considered usable.
   To run a verified headless request through an installed adapter, use `python3 plugin/scripts/router.py cross-run antigravity-cli --print "Reply exactly OK" --output-format stream-json`.
   To try Codex, Antigravity CLI and Gemini CLI in one in-memory failover request, use `python3 plugin/scripts/router.py cross-auto-run "Reply exactly OK"`. This command never edits native CLI configuration or copies credentials.
5. Run `python3 plugin/scripts/router.py setup --source cc-switch --auto` to prepare the service and activate the current eligible Codex model. If the current model is not in the verified catalog, the command stops before changing the route and opens the local settings page for an explicit choice.
6. Fully quit and reopen Codex to load the model catalog. For an IDE extension, restart the editor window.

The installer places the companion in `~/Applications`, registers the Codex plugin, and opens local settings. It retains the original CC Switch application and existing account store. Keep CC Switch's Codex connection mode on **Direct**.

Use the share ZIP for the complete installation. The smaller plugin ZIP is intended for an existing companion installation.

## Everyday use

Keep the companion running and continue choosing models inside Codex. Manage accounts, API keys, and reauthentication in CC Switch. Account changes normally sync within about five seconds; the local model catalog updates periodically and can also be refreshed from settings.

API standby is billed by OpenAI. Keys in the same organization may share usage limits. Use authorized accounts within the same approved data and organizational policy boundary. Detailed connection, context, and routing limitations are documented in [use cases](docs/use-cases.md#boundaries).

### Manage and restore

From this source checkout, run:

```sh
python3 plugin/scripts/router.py status
python3 plugin/scripts/router.py clients
python3 plugin/scripts/router.py setup --source cc-switch --auto
python3 plugin/scripts/router.py settings
python3 plugin/scripts/router.py restore --history
python3 plugin/scripts/router.py stop
```

For an installed copy, use `scripts/router.py` inside the installed plugin directory. Restore the connection before stopping or uninstalling the background service. Disabling the Codex plugin alone leaves the separately installed LaunchAgent running.

Standalone credential management is available through `setup --source local`. See the [setup skill](plugin/skills/setup-router/SKILL.md) for configuration details.

## Documentation

- [Architecture](docs/architecture.md) — component responsibilities and local integration
- [Cross-CLI architecture](docs/cross-cli-architecture.md) — adapter boundaries and persistent-field compatibility
- [AI setup guide](docs/ai-setup.md) — one command sequence for an Agent to discover, configure, verify and restore clients
- [Real E2E program](docs/real-e2e-program.md) — RouteFuse convergence ledger, real CLI/model E2E, recovery and release gates; [ledger](docs/convergence-ledger.md)
- [Search and discovery](docs/search-discovery.md) — measured public-release visibility plan
- [Product site](site/index.html) — static SEO landing page for first-party hosting
- [Why RouteFuse exists](site/why-route-fuse.html) — architecture story and measured capability boundaries
- [Use cases](docs/use-cases.md) — workflows, account boundaries, and billing
- [Compatibility and verification](docs/verification.md) — supported evidence and release scope
- [Roadmap](docs/roadmap.md) — upcoming product work
- [Contributing](CONTRIBUTING.md) — source preparation, builds, and development
- [Security](SECURITY.md) — credential handling and reporting vulnerabilities

## License and acknowledgments

This project's code is released under the [MIT License](LICENSE). It builds on [CC Switch](https://github.com/farion1231/cc-switch), [CLIProxyAPI](https://github.com/router-for-me/CLIProxyAPI), and TOMLKit; see [third-party notices](THIRD_PARTY_NOTICES.md) for licenses and provenance.

RouteFuse is an independent community project, unaffiliated with OpenAI or the upstream maintainers.
