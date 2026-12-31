# RouteFuse 4-Key API Rotation & SSE Bootstrap Root-Cause Verification

- Case: `RF-B4-API-4KEY-ROTATION-20261231`
- Evidence level: R3
- Date: 2026-12-31

## Root cause found

1. **Engine defect (`CLIProxyAPI 8.0.76`)**: OpenAI `/v1/responses?stream=true` emits HTTP `200 text/event-stream` containing `response.created` → `response.in_progress` → `event: error` (`credit_balance_exhausted`) → `response.failed`. Engine `8.0.76` terminated at `api-2` (502) and never reached `api-3` or the funded `api-4`.
2. **Fix**: Upgraded `plugin/scripts/engine-release.json` to **`CLIProxyAPI 8.1.43`** (SHA-256 verified for `arm64` and `x86_64`) and moved `stream-bootstrap-buffering: true` to canonical `oauth.providers.codex`.
3. **Real R3 retest on `8.1.43`**:
   - Turn 1 (Plan): completed in `3.74 s`.
   - Turn 2 (`api-only`): rotated across **all 4 real API keys** (`api-1` 401 expired → `api-2` SSE `credit_balance_exhausted` → `api-3` SSE `credit_balance_exhausted` → `api-4` funded key reached in `3.64 s`).
   - `api-4` returned OpenAI's real org policy error: an organization enrolled in the monthly ChatGPT API Credits benefit cannot be used for Codex usage unless an Organization Owner cancels that benefit (a non-Codex `/v1/responses` call on `api-4` succeeds with HTTP 200).
   - Turn 3 (return to Plan): completed on the same thread in `3.73 s` with the synthetic marker retained.
4. **Native `config.toml`**: unchanged.

## External user actions needed

- Renew or remove expired `OpenAI API 1`.
- Replenish or remove empty `OpenAI API 2` and `OpenAI API 3`.
- For `OpenAI API 4`, either use an API key from an organization **not** enrolled in the monthly ChatGPT API Credits benefit, or have an Organization Owner cancel the benefit if Codex API standby is desired.
- Re-authenticate the single unavailable Plan account inside CC Switch (5 of 6 Plans leased cleanly).
