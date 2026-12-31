# RouteFuse real interruption after output

- Case: `RF-FAIL-REAL-INTERRUPT-20261231`
- Evidence level: R3
- Real path: Codex CLI through RouteFuse `cross-auto-run`; wrapper terminated the real client after the first agent message
- Expected: `partial_output_no_retry`, one attempt, no Antigravity retry
- Result: see the redacted JSON receipt

The receipt stores event types and the routing decision only. It does not store raw prompts, responses, credentials or private paths.
