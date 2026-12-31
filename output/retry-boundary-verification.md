# RouteFuse bounded credential retry boundary

- Case family: pre-output quota retry and partial-output no-replay
- Harness: real CLIProxyAPI 8.0.76 binary with a local upstream fixture
- Production config under test: `request-retry=1`, `max-retry-credentials=8`

Results

- A first credential returning 429 before any response event rotated once to the second credential and completed
- A first credential returning 401 before any response event rotated once to the second credential and completed
- A first credential emitting partial text and then disconnecting was not replayed to the second credential
- The partial response retained a stream error boundary

Receipt: `output/retry-boundary-verification.json`

This closes the engine-level safety invariant. Natural provider quota exhaustion remains a separate live-provider case.
