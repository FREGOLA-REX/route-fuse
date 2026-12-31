# RouteFuse cross-CLI write and restore boundary audit

- Case: `RF-CAP-CLI-WRITE-BOUNDARY-20261231`
- Evidence level: R2

## Antigravity CLI

`agy --help` exposes model, project, settings, sandbox, mode and stream controls. It exposes no public RouteFuse-style route write or restore command. The native `~/.gemini/antigravity-cli/settings.json` shape observed in this environment contains presentation settings rather than a provider route projection. The CLI owns its authentication and remote project state.

## Gemini CLI

`gemini --help` exposes model, prompt, approval, sandbox, session and extension controls. It exposes no route write or restore command. The native config shape contains security authentication selection and user settings, with no stable provider projection that RouteFuse can own safely. The real native request remains blocked at the current authentication boundary, so tool-call and restore receipts cannot be accepted.

## Decision

Keep `canWriteRoute=false` and `canRestore=false` for both clients. Implementing writes by editing opaque native state or copying credentials would create a second configuration owner and would not satisfy the product acceptance contract. The next valid promotion to write support requires an official, stable, reversible native configuration protocol and real write, restore, tool-call and failure/recovery receipts.


Real refusal probes also passed. `cross-activate` and `cross-restore` returned the explicit adapter-not-accepted refusal for both Antigravity CLI and Gemini CLI. No native configuration was changed.
