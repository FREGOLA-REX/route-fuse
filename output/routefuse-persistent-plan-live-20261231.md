# RouteFuse persistent Plan live E2E

- Case: `RF-B3-PERSISTENT-20261231`
- Evidence level: R3
- Path: real Codex CLI → isolated RouteFuse service → CC Switch Plan lease → `<redacted-model>`
- Mode: `persistent`
- API fallback: removed from the temporary test instance
- Result: completed successfully
- Plan-only isolation: passed
- User native Codex configuration digest unchanged: passed

This is a real Plan inference in the current authorized environment. It does not prove API fallback, natural quota recovery, or cross-account encrypted-context portability. The JSON receipt contains only a redacted summary.
