# RouteFuse retry boundary verification

- Engine: `CLIProxyAPI 8.1.43` (`oauth.providers.codex.stream-bootstrap-buffering: true`)
- Fixture scope: local loopback mock upstream; no real credentials, prompts, or private paths
- Verified checks (`tests/smoke_retry_boundary.py`):
  - `pre_output_rotates_once`: HTTP 429 JSON rotates `first` → `second` (`RETRY_OK`)
  - `pre_output_auth_rotates_once`: HTTP 401 JSON rotates `first` → `second` (`RETRY_OK`)
  - `sse_quota_rotates_all_four_keys`: HTTP 401 → HTTP 200 SSE `credit_balance_exhausted` → HTTP 200 SSE `credit_balance_exhausted` → HTTP 200 SSE `RETRY_OK` (`key1` → `key2` → `key3` → `key4`)
  - `partial_output_does_not_replay`: stream disconnect after `PARTIAL` delta stops at `first` with zero replay
- Receipt: `output/retry-boundary-verification.json`
