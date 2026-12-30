# Changelog

## 0.3.0-beta.6 — RouteFuse partial-output failover fix

- Stop cross-CLI automatic replay after a failed attempt has emitted model text or tool events.
- Preserve the failed attempt receipt with `partial_output_no_retry` for caller-visible recovery.
- Add a regression test for the no-replay boundary and publish RouteFuse beta6 assets.

- Add non-secret native-auth readiness hints to `clients` discovery for Gemini CLI and Antigravity CLI. Hints remain explicitly unverified until a real short request succeeds, and the Gemini auth-boundary probe now records browser-login waits without claiming a model response.

## 0.3.0-beta.3 — compatibility maintenance release

- Accept Antigravity CLI 1.6.5 and newer patch versions during discovery and real stream execution.
- Keep the cross-CLI acceptance suite resilient to client patch updates while preserving the minimum supported version boundary.

## 0.3.0-beta.2 — RouteFuse cross-CLI beta

- RouteFuse product name and public product site updates.
- Codex, Antigravity CLI and Gemini CLI discovery with normalized headless events.
- In-memory `cross-auto-run` failover with attempt receipts and no native config writes.
- Persistent Plan compatibility boundary and real cross-CLI E2E evidence.
- Updated bilingual AI setup instructions and release verification records.

## 0.3.0-beta.6 — RouteFuse unified product release

- Unified product-facing name as RouteFuse across plugin UI, installer, README, Pages and release assets.
- Added cross-CLI authentication readiness hints and hardened Gemini timeout failover handling.
- Added 25-suite acceptance evidence, including 54 Agent Habitat tests and 12/12 corner-case E2E.

## 0.3.0-beta.1 — first public beta

- Product-facing English and Simplified Chinese documentation, use cases, security boundaries, roadmap, and contribution guide.
- Reconstructable CC Switch companion using a checksum-pinned upstream archive and a maintained patch.
- Public source excludes user data, development caches, local reports, compiled output, and unlicensed latest-catalog snapshots.
- MIT-licensed bootstrap catalogs; newer catalogs refresh into private runtime storage on first use and periodically.
- Source audit and deterministic unit CI; a separate manual companion build workflow.

## 0.2.1 — local prototype

- User-controlled default model, including validated gpt-6.2-sol transport and model-picker entries.
- Preserve reasoning and model preferences during same-model activation.
- Persistent catalog updates with rollback, shared client model catalog, and native writer-lease-aware history migration.

## 0.2.0 — local prototype

- Authenticated CC Switch loopback bridge, access-only leases, account/key synchronization, delegated activation/restore, and macOS companion packaging.

## 0.1.x — local prototype

- Standalone local router, setup/manage Codex skills, API standby, and backed-up history migration.

## Post-release acceptance — 2026-11-18

- Real already-exhausted Plan to Plan/API failover passed through the native client, preserving model and same-thread synthetic context.
- The published macOS share ZIP passed 18 core installation checks on a fresh Apple Silicon macOS 15.8.2 hosted VM.
- Added opt-in real inference and credential-free clean installation harnesses, redacted reports, and a manual CI workflow.
- Browser quarantine approval, interactive first login, signing/notarization, natural depletion transitions, and reset recovery remain separate open gates.
- Release ZIPs are unchanged; their recorded checksums still identify the exact installer accepted by the hosted run.
