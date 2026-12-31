# RouteFuse live failover preflight

- Case: `RF-B4-PREEXHAUSTION-PREFLIGHT-20261231`
- Evidence level: R2
- Command: `CODEX_ROUTER_LIVE_PROBE=1 python3 tests/live_failover.py`
- Result: blocked before inference
- Reason: the current CC Switch environment did not simultaneously expose a genuinely exhausted Plan, an available Plan and an authorized official API source

No artificial upstream error was injected and no failover result was claimed. The Plan/API acceptance gate remains open.
