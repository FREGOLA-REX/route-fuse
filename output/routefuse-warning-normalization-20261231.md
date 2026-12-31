# RouteFuse warning normalization root-cause record

Date: 2026-12-31

## Case

`B2-CODEX-WARN-001` exercised a real Codex `cross-auto-run` request through the local RouteFuse checkout.

## Observed before repair

The real Codex request completed successfully, but four native `item.completed` events with `item.type=error` and `severity=warning` were normalized as `router.cli.event.v1` events with `type=error`. The warnings were caused by the current native Codex configuration reporting a deprecated multi-agent feature setting and an ignored MCP configuration field. The model request still returned the expected marker and `turn.completed`.

This classification made a successful request look like it contained provider errors and reduced the diagnostic quality of the receipt.

## Root cause

`plugin/scripts/routefuse/cross_cli.py` mapped every Codex `item.completed` item whose type was `error` to the normalized `error` event without considering the native `severity` field.

## Repair

The normalization owner now maps native `severity=warning` to normalized `warning`, keeps `severity=error` as `error`, and preserves the original payload. A unit case covers both levels.

## Retest

Commands:

```text
python3 -m pytest -q
python3 tests/smoke_cross_cli_auto.py
```

Results:

- Unit tests: 42 passed.
- Real Codex completion: passed.
- Codex normalized event sequence changed from four `error` events to four `warning` events, followed by progress, text delta and completed.
- Real Gemini native authentication failure remained an `auth` attempt receipt.
- Real Antigravity CLI 1.6.6 fallback completed successfully.

No raw prompt, credential, account identifier or private path is stored in this record. This is a CLI receipt case, so no UI screenshot was applicable. Browser and settings-page cases remain in the Ego Lite batch.
