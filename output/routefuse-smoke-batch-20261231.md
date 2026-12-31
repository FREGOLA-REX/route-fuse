# RouteFuse real and smoke batch record

Date: 2026-12-31

## Environment

- Checkout: RouteFuse beta6 maintained checkout
- Branch: `main`
- Product: RouteFuse beta6
- Host: macOS Apple Silicon
- Real CLIs: Codex, Antigravity CLI 1.6.6, Gemini CLI 0.74.1
- Evidence policy: local loopback fixtures are labelled separately from real CLI and model requests

## Batch results

| Case | Result | Evidence class | Notes |
|---|---|---|---|
| `pytest` | PASS, 42 tests | R0 | Includes Codex warning/error normalization regression |
| `smoke_service.py` | PASS | R1/R2 | HTTP auth, Origin/Host rejection, OAuth handoff, private key handling, restore, LaunchAgent crash recovery and stop |
| `smoke_scheduler.py` | PASS | R1/R2 | Plan priority, simulated quota transitions, real Codex client continuation. Upstream quota is a local fixture |
| `smoke_cc_service.py` | PASS | R1 | Access-only lease renewal, refresh-token exclusion, writer ownership, mode changes and deletion cleanup against a loopback CC contract |
| `smoke_install.py` | PASS | R1/R2 | Native plugin and skill discovery, writer lease and release after closed thread |
| `smoke_persistent.py` | PASS | R1 | `disabled` engine boundary and developer instruction preservation through local mock upstream |
| `smoke_cross_cli_run.py` | PASS | R2 | Real Antigravity CLI stream normalization and completion |
| `smoke_gemini_cli.py` | PASS | R2 | Real Gemini CLI 0.74.1 invocation reached native authentication boundary. No model success claim |
| `smoke_cross_cli_auto.py` | PASS | R3 | Real Codex completion, Gemini native auth failure receipt, Antigravity completion |
| `smoke_cross_cli_soak.py --iterations 3` | PASS, 3/3 | R3 | Three consecutive real cross-CLI iterations completed with no RouteFuse child left behind |

## Open boundaries

- Natural provider depletion and reset recovery remain open.
- Gemini successful authenticated model/tool path remains open in this environment.
- Antigravity and Gemini native route write, restore and tool-call receipts remain deliberately closed.
- Streaming interruption after output, tool-call interruption, image input and long-context quality remain open.
- External user cohort and independent-machine stability remain open.

## Cleanup

Ignored Python bytecode and pytest cache directories were removed after the batch. Release archives and sanitized JSON receipts were retained. No RouteFuse test child process remained after the batch.
