# Changelog

## 0.3.0-beta.7 — SSE bootstrap failover, bilingual UI & public launch polish (2026-12-31)

- Upgrade bundled engine pin to CLIProxyAPI `8.1.43` with canonical `oauth.providers.codex.stream-bootstrap-buffering: true`, fixing pre-output rotation across HTTP 200 SSE `insufficient_quota` / `credit_balance_exhausted` responses (verified on 4-key loopback fixture + live rotation).
- Add non-secret native-auth readiness hints to `clients` discovery for Gemini CLI and Antigravity CLI, and expand Gemini `auth` failure `nextAction` to cover `GEMINI_API_KEY`, Google Cloud / Enterprise projects, and Antigravity CLI (`agy`).
- Add bilingual EN / 简体中文 switcher to the local settings UI with automatic browser-language detection and `localStorage` persistence; localize `plugin/plugin.json` metadata to English.
- Migrate public repository, Pages, sitemap, robots, and release references to `FREGOLA-REX`, add a `1200×630` PNG social preview card (`site/og-image.png`), and refresh `docs/hero.svg`.
- Harden `scripts/audit_source.py` (`135` audited worktree source files) to also reject stale handles, unrelated project names, and internal model codenames in public source; expand unit suite to `42/42`.

## 0.3.0-beta.6 — RouteFuse no-replay failover & cross-CLI release (2026-12-30)

- Stop cross-CLI automatic replay after a failed attempt has emitted model text or tool events, preserving `partial_output_no_retry` in the attempt receipt.
- Unify product naming as RouteFuse across the plugin UI, installer, README, Pages, and release assets (`38` Router unit tests, `133` audited source files, `CLIProxyAPI 8.0.76`).

## 0.3.0-beta.3 — compatibility maintenance release

- Accept Antigravity CLI 1.6.5 and newer patch versions during discovery and real stream execution.
- Keep the cross-CLI acceptance suite resilient to client patch updates while preserving the minimum supported version boundary.

## 0.3.0-beta.2 — RouteFuse cross-CLI beta

- RouteFuse product name and public product site updates.
- Codex, Antigravity CLI and Gemini CLI discovery with normalized headless events.
- In-memory `cross-auto-run` failover with attempt receipts and no native config writes.
- Persistent Plan compatibility boundary and real cross-CLI E2E evidence.
- Updated bilingual AI setup instructions and release verification records.

## 0.3.0-beta.1 — first public beta

- Product-facing English and Simplified Chinese documentation, use cases, security boundaries, roadmap, and contribution guide.
- Reconstructable CC Switch companion using a checksum-pinned upstream archive and a maintained patch.
- Public source excludes user data, development caches, local reports, compiled output, and unlicensed latest-catalog snapshots.
- MIT-licensed bootstrap catalogs; newer catalogs refresh into private runtime storage on first use and periodically.
- Source audit and deterministic unit CI; a separate manual companion build workflow.

## 0.2.1 — local prototype

- User-controlled default model, including validated model transport and model-picker entries.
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
