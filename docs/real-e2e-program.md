# RouteFuse real E2E and convergence program

Date: 2026-12-31

## Goal

Bring RouteFuse to a measured beta acceptance state through repeated real user-path tests. The acceptance target is a clean local control plane for Codex, Antigravity CLI and Gemini CLI on macOS. Every claim must be reconstructed from a receipt, a versioned environment, and an observed result.

This program has one product scope: RouteFuse. Unrelated products are not part of the RouteFuse acceptance gate. The durable case board is [docs/convergence-ledger.md](convergence-ledger.md).

## Three-dimensional review rule

Every case is reviewed in three dimensions.

1. **Design fit** checks whether the capability belongs to the documented owner, preserves the intended boundary, and has a clear failure state.
2. **Correct use** checks the real user path through the installed entry point, frontend or local service, native CLI, backend engine, provider and receipt store.
3. **Outcome quality** checks the visible result, provider selection, context boundary, latency, error wording, redaction, recovery and absence of duplicate side effects.

A case cannot be accepted because a function returned the expected value. It needs observed evidence from the real path. Protocol fixtures remain useful for fault injection, but they are labelled separately from real provider evidence.

## Architecture under test

```text
User or Agent
    -> RouteFuse installer / local settings / CLI entry point
    -> Router service and scheduler
    -> adapter and compatibility layer
    -> CLIProxyAPI / CC Switch lease owner
    -> Codex, Antigravity CLI or Gemini CLI
    -> normalized events and receipt store
    -> status, restore and user-visible result
```

Ownership rules remain explicit.

- CC Switch owns account credentials, refresh credentials and Codex native configuration.
- RouteFuse owns admission, provider selection, cooldown, compatibility mapping, receipts and redaction.
- A native CLI owns its own authentication and client configuration.
- The installer owns process registration and package verification.
- The evidence writer is the only writer of test receipts.

## Acceptance waves

### Wave 0 — repository and environment convergence

- Confirm the authoritative checkout, branch, release version and executable paths.
- Run source audit, unit tests, compile checks and `git diff --check`.
- Remove stale docs, obsolete tests, ignored build output and temporary processes.
- Record macOS, architecture, Python, Codex, Antigravity CLI, Gemini CLI, CC Switch and engine versions.
- Ensure no credential, raw request body, private path or raw transcript enters evidence.

### Wave 1 — module boundaries

- Catalog normalization and `persistent` compatibility.
- CC Switch lease and writer ownership.
- Scheduler priority, cooldown, cancellation, timeout, idempotence and restore.
- Cross-CLI discovery and normalized event schema.
- Receipt redaction and no-replay boundary.
- Service authentication, lifecycle and crash recovery.
- Installer, checksum and uninstall behaviour.

### Wave 2 — real provider paths

- Real Codex request through the installed RouteFuse path.
- Real Antigravity CLI `stream-json` request through `cross-run`.
- Real Gemini CLI invocation through its native protocol, recording success or the native authentication/quota boundary without reclassifying it.
- Real Gemini-first to Antigravity failover.
- Real persistent Plan canary through CC Switch with API routes removed from the temporary test instance.
- Real pre-exhausted Plan failover when an authorized exhausted Plan, available Plan and API source are simultaneously present.

### Wave 3 — interruption and recovery

- Process exit before output.
- Process exit after text output.
- Process exit during a tool call.
- Timeout with and without output.
- Service restart during an active request.
- Route restore after a successful request and after a failed request.
- Duplicate invocation and uncertain side-effect handling.
- Natural quota reset and return to the preferred Plan, when the provider exposes a measurable reset.

### Wave 4 — user-facing and adversarial review

- Clean install on an isolated macOS user home.
- Existing CC Switch configuration and unrelated settings preservation.
- Invalid model, unsupported reasoning level and missing native CLI.
- Credential removal, reauthorization and stale lease.
- Malformed JSONL, oversized output, hostile tool fields and path-like diagnostic text.
- Concurrent requests, cancellation and repeated start/stop.
- Settings page, status output, restore output and error messages reviewed by an agent through Ego Lite with screenshots.
- Promotion page, README, release assets and setup guide checked against the accepted capability matrix.

## Real-case matrix

| Case family | Real path | Required evidence | Acceptance boundary |
|---|---|---|---|
| Codex completion | `router.py` or installed plugin -> service -> CC Switch lease -> Codex | event receipt, model, provider, response hash, latency, screenshot where UI is involved | exact marker or task result, no credential or raw prompt leakage |
| Persistent Plan | isolated `CODEX_HOME` -> RouteFuse -> real Plan | config digest before/after, model, normalized request fields, completion receipt | `persistent` maps only to accepted boundary and developer instruction survives |
| Plan failover | real exhausted Plan -> available Plan | usage state, failed provider receipt, successful provider receipt, same-thread boundary | no artificial failure, no duplicate user-visible output |
| API standby | real exhausted Plans -> authorized API source | provider usage receipts and successful response | API project and billing boundary explicit |
| Gemini native | native Gemini CLI -> JSONL adapter | version, exit, native event or native auth/quota error | no claim of full support from discovery alone |
| Antigravity native | native `agy` -> JSONL adapter | normalized lifecycle, response hash, duration | real completion and stable event schema |
| Cross-CLI failover | Gemini first -> Antigravity second | attempt order, native failure reason, selected provider, final response | only retry before output, preserve failed receipt |
| Interrupted stream | real process or controlled process fault | partial output flag, process state, retry decision | no replay after text or tool side effect |
| Service recovery | LaunchAgent/service stop and restart | PID lifecycle, health, request after restart | one owner, no orphan process, receipt continuity |
| Installer | release/share ZIP on clean home | checksum, installed paths, permissions, launch state, screenshot | manual approval boundaries are visible and documented |
| Agent browser path | Ego Lite opens local settings and public pages | screenshots, visible controls, URL, page state | user-visible wording matches actual capability matrix |

## Test record contract

Each record must contain:

- stable test ID and wave
- checkout commit and release version
- host and tool versions
- authorization scope and whether the call can incur cost
- exact entry point and user action
- redacted request summary
- provider and credential class, never identifiers or tokens
- event sequence and receipt path
- visible result and quality assessment
- screenshot path for UI or browser cases
- failure root cause, affected owner and one structural fix
- retest command, retest evidence and remaining limitation

A failed test is recorded before repair. A repair is accepted only after the original case and the new corner case are rerun from a clean process. A fixture result cannot close a real-provider gap.

## Evidence and cleanup gates

- `python3 -m pytest -q`
- `python3 scripts/audit_source.py`
- `python3 -m compileall -q plugin/scripts tests`
- `git diff --check`
- service, scheduler, CC Switch and installer smoke
- cross-CLI discovery, real cross-run, automatic failover and soak
- opt-in live probes only with authorized current credentials
- no leftover Router, CLI, browser task, temporary directory or generated private artifact

## Stop conditions

Do not mark RouteFuse fully accepted when any of these remain unresolved.

- A provider is advertised as supported without real auth, request, recovery and permission evidence.
- A simulated quota or cooldown failure is described as natural provider exhaustion.
- The same state is written by more than one owner.
- A route change can replay text or a tool side effect.
- A receipt contains a secret, raw prompt, raw provider header, private path or unredacted account identity.
- The public README, setup guide, product page and verification document disagree about support.

## Current baseline

- Unit tests: 42/42
- Source audit: 135 audited worktree source files (`python3 scripts/audit_source.py --worktree`)
- Real Codex completion: passed
- Real Antigravity CLI 1.6.6 completion: passed
- Real Gemini native authentication boundary: recorded
- Real Gemini-to-Antigravity failover: passed
- Three real cross-CLI soak iterations: passed
- Full provider write/restore for Gemini and Antigravity: open
- Natural quota depletion and recovery: open
- External user cohort: open
