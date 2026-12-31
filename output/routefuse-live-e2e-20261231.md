# RouteFuse live E2E record

- Case: `RF-R3-LIVE-E2E-20261231`
- Recorded: 2026-12-31 UTC
- RouteFuse: `0.3.0-beta.6`
- Real CLI versions: Codex `0.180.0-alpha.5.1`, Antigravity `1.6.6`, Gemini `0.74.1`

## Passed

- Unit suite `42/42`
- Source audit `133` indexed files with no credential or private-path matches
- Real Codex `cross-auto-run` completed with `ROUTEFUSE_REAL_E2E_OK`
- Codex warning items normalized as `warning`, while request failure remains `error`; machine-specific payload paths are redacted at the adapter boundary
- Real Antigravity `stream-json` request completed
- Gemini native request reached the CLI and recorded the native `auth` boundary
- Gemini → Antigravity automatic fallback completed and preserved the Gemini failure receipt
- Three real cross-CLI soak iterations passed
- Real persistent Plan canary completed on `<redacted-model>` with API fallback removed
- Service, scheduler, CC Switch and installer smoke passed
- Ego Lite real settings-page flow loaded the active linked state and refreshed the model catalog. Screenshot: `output/routefuse-egolite-local-settings-20261231.png`

## Blocked or incomplete

- Plan → API same-thread continuation reached the API provider but returned `Quota exceeded. Check your plan and billing details.` The failure is recorded in `output/routefuse-api-continuation-live-20261231.json` and the redacted live probe receipt.
- Natural exhausted-Plan failover was not claimed because the environment did not provide a genuine exhausted Plan, a healthy Plan and an authorized API source at the same time.
- Antigravity and Gemini route write/restore remain refused until their real write and restore receipts pass. Gemini completion now requires an explicit success status or response field.

## Cleanup

No temporary RouteFuse probe process remained. The user's existing RouteFuse service and engine were left running.
