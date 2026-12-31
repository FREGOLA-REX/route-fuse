# RouteFuse real Codex quality matrix

- Case: `RF-CODEX-QUALITY-MATRIX-20261231`
- Evidence level: R3
- Path: real Codex CLI → RouteFuse `cross-auto-run` → local router service → provider
- Cases: plain response, Chinese/English response, read-only tool-call request and long input
- Result: 4/4 completed with the expected markers
- Tool case: observed `tool_call` and `command_execution` events, then a completed response
- Warning handling: four native configuration warnings remained visible as normalized `warning` events in each case
- Receipt: `output/routefuse-codex-quality-live-20261231.json`

The receipt stores only response hashes, lengths, event summaries and case checks. It does not store raw prompts, raw responses, credentials or private paths.
