# Verification and release claims

## Evidence from the local prototype

- Python unit tests cover configuration restore, history provider metadata, native writer leases, access-only lease rotation, source loss, account removal/reauthorization, key rotation, model inheritance, and catalog rollback.
- Native Rust HTTP tests cover bridge authentication, Origin/Host rejection, access-only responses, model-catalog configuration, preservation of model preferences, route restore, and account removal.
- Local engine smoke checks exercise live configuration changes and a synthetic new-model catalog generation.
- CLI 0.167 and 0.169 app-server checks discovered both plugin skills and multiple native model choices.
- Real inference completed in a temporary subscription-only route and then an explicitly API-only continuation of the same thread, retaining a synthetic context marker (model identifiers redacted in public receipts).

## Real quota failover acceptance — 2026-11-18

[Redacted evidence](acceptance/real-exhaustion-2026-11-18.json), reproducible opt-in harness: `tests/live_failover.py`.

The real CC Switch bridge provided access-only leases. The provider usage endpoint identified two already-exhausted subscription credentials (100% used, `allowed=false`, `limit_reached=true`). Separate isolated gateways used the production engine version and routing configuration; eligible source sets were fixed before each request. No artificial upstream errors, quota edits, or mid-request mode changes were used.

| Case | Actual engine evidence | Native client outcome |
| --- | --- | --- |
| Exhausted Plan to available Plan | OAuth failure with usage-limit error, then OAuth success | Same thread completed in 6.38 s and retained the synthetic marker |
| Two exhausted Plans to official API | Two OAuth quota failures, then `auth_type=apikey` success | Same thread completed in 7.82 s and retained the marker |

Both requests and successful upstream responses preserved the requested model (redacted in public receipts). The user's native configuration digest remained unchanged. Raw usage records were reduced in memory to nonidentifying fields; public evidence contains no account IDs, login names, keys, tokens, raw headers, or private transcripts. The final opt-in run exited successfully with all assertions passing. Usage telemetry was enabled before each isolated engine started; production telemetry settings were unchanged.

## Clean macOS installation acceptance — 2026-11-18

[GitHub run](https://github.com/FREGOLA-REX/route-fuse/actions/runs/44253380230) · [redacted report](acceptance/clean-macos-2026-11-18.json) · harness: `tests/clean_macos_install.py`.

All **18 checks passed** on a new GitHub-hosted Apple Silicon VM running **macOS 15.8.2**, with **official Codex CLI 0.169.0**. The test used the real VM user's home, first asserted no existing CC Switch/router/native authentication/configuration, then downloaded the published `0.3.0-beta.1` share ZIP and verified its SHA-256. No developer checkout, existing engine binary, user login, or credential fixture was used as the installed payload.

Covered: both executable installer commands; full Python installer; companion placement and signature verification; LaunchAgent/engine start; empty-account bridge connection; no implicit activation or native auth creation; private runtime file permissions; native plugin/skill discovery and writer-lease handling; repeated installation; uninstall stopping the engine while retaining private data. The native loader subtest used an additional temporary `CODEX_HOME` on that VM. The full installation kept the actual user home and did not repurpose `HOME`.

**First-download security approval remains an open manual gate.** The runner reported `assessments enabled` and `spctl --assess` rejected the ad-hoc-signed companion. The test did not set browser-download quarantine, disable Gatekeeper, approve an OS prompt, or perform interactive OAuth. A successful unquarantined VM installation therefore does not establish a frictionless Finder/browser installation on a physical Mac. Developer ID signing/notarization and interactive first-install/login acceptance remain outstanding.

## Persistent mode boundary acceptance — 2026-12-30

The local two-hop harness `tests/smoke_persistent.py` runs the installed Codex CLI through CLIProxyAPI and a local mock upstream. It verified that Codex sends `reasoning.effort="disabled"` for the `persistent` client mode, that the router accepts this value after catalog normalization, and that the developer items still contain the persistent instructions. The harness does not call a real upstream model and does not prove natural quota recovery.

The opt-in harness `tests/live_persistent_cc_probe.py` additionally completed one real Plan request (model redacted) through the CC Switch bridge using `model_reasoning_effort="persistent"`, with API routes removed from the temporary Router. The user's native Codex configuration digest remained unchanged. This proves the real Plan path and boundary fix. It does not prove API fallback, natural quota recovery, or a real upstream request body inspection.

A separate real Plan-to-API continuation canary on CLIProxyAPI `8.0.76` originally stopped after two API credentials because OpenAI `/v1/responses?stream=true` emits HTTP 200 SSE `response.created` → `response.in_progress` → `error` (`credit_balance_exhausted`) → `response.failed`, which `8.0.76` did not rotate past. Upgrading the engine pin to **CLIProxyAPI `8.1.43`** with canonical `oauth.providers.codex.stream-bootstrap-buffering: true` fixed this root cause: in the 2026-12-31 retest, RouteFuse rotated across all four configured API credentials (expired `401`, two SSE `credit_balance_exhausted` failures, and the funded fourth key). The fourth key returned OpenAI's real organization policy error (`monthly API Credits benefit` organizations cannot be used for Codex usage without an owner opt-out), so API-only Codex continuation remains blocked by external org policy rather than a RouteFuse rotation defect. Turn 3 returned cleanly to Plan on the same thread and retained the synthetic context marker.

The bundled catalog projection adds `disabled` only for models whose client catalog declares persistent mode or persistent instructions. The client catalog is preserved, so the persistent developer instructions remain available to Codex.

## Cross-CLI adapter acceptance — 2026-12-30

The Router discovers installed `agy` and `gemini` executables and normalizes their public headless JSONL events into `router.cli.event.v1`. A real Antigravity 1.6.6 stream-json request returned `OK`. Gemini CLI 0.74.1 discovery and the correct `--prompt ... --output-format stream-json` invocation reached the native CLI, which returned its current personal-account authentication boundary. A deliberate `cross-auto-run` with Gemini first and Antigravity second recorded the Gemini `auth` failure and then completed successfully on Antigravity. No client configuration or credential file was copied.

The cross-CLI adapter currently accepts discovery, stream observation and one-shot in-memory failover. Native route writes and restore stay refused until each client has a real write receipt, restore receipt, tool-call receipt and failure/recovery receipt. This is a capability boundary rather than a simulated support claim.

## Historical beta6 full-chain acceptance — 2026-12-30

The `0.3.0-beta.6` release batch passed 38 Router unit tests, a 133-file source audit, a native plugin installer smoke test, a real Codex `cross-auto-run` request, a real Antigravity CLI `cross-run` request, and a real Gemini-to-Antigravity automatic failover request. The RouteFuse `beta6` package scan, companion build, ad-hoc signature verification, and package SHA-256 manifest were recorded permanently in `docs/acceptance/routefuse-beta6-publication-20261230.md`.

## Current beta7 candidate verification — 2026-12-31

The `0.3.0-beta.7` candidate batch (upgraded to `CLIProxyAPI 8.1.43` with `stream-bootstrap-buffering: true` and bilingual EN/ZH UI) passes:
- **Unit tests & source audit (`R0`)**: `42/42` Router unit tests (`python3 -m unittest discover -s tests -p "test_*.py"`), `node --check plugin/scripts/ui/app.js`, and `135` audited worktree source files (`python3 scripts/audit_source.py --worktree`, zero credential/path/handle leaks).
- **10-suite smoke batch (`output/routefuse-smoke-batch-20261231.md`)**: explicitly separated by evidence class — R1 loopback fixtures (`smoke_cc_service.py`, `smoke_persistent.py`, `smoke_retry_boundary.py` including 4-key SSE `RETRY_OK` & `partial_output_no_retry`), R1/R2 hybrid local suites (`smoke_service.py`, `smoke_scheduler.py`, `smoke_install.py`), and R2/R3 real CLI runs (`smoke_cross_cli_run.py`, `smoke_gemini_cli.py`, `smoke_cross_cli_auto.py`, `smoke_cross_cli_soak.py`).
- **Live 4-key SSE rotation (`R3`, `output/routefuse-api-4key-rotation-live-20261231.md`)**: rotated past expired key #1 (`401`) and SSE-exhausted keys #2/#3 right onto funded key #4 (declined by OpenAI's monthly ChatGPT API Credits org policy, after which Turn 3 resumed on Plan with synthetic marker intact). Release packaging and SHA-256 manifest for `v0.3.0-beta.7` are cut upon publication.

## What remains unverified

These tests begin with already-exhausted credentials. They do not observe natural depletion from available to exhausted, quota reset, automatic return after real replenishment, or replay of an already-streaming response. Simulated cooldown/recovery tests remain separate evidence. A retained synthetic marker is not a guarantee that arbitrary encrypted reasoning state can move between accounts/projects. No Intel or Apple-notarization claim is made.

The public-beta packaging reuses the companion implementation. Private runtime reports, real identifiers, credential stores, conversation logs, and development-path artifacts are excluded from public source.

## Reproduce safely

Run unit tests without credentials. Use synthetic fixtures for engine/native smoke checks. Real inference requires explicit `CODEX_ROUTER_LIVE_PROBE=1`, an installed native client, an authorized running companion, and valid Plan/API access. It can incur charges. Never use another person's login as an implicit test fixture.
