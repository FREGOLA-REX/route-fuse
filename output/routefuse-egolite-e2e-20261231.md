# RouteFuse Ego Lite E2E record

Date: 2026-12-31

## Real user path

Ego Lite task space `routefuse-egolite-audit` opened the public GitHub repository and the first-party Pages product site in a real browser context.

### GitHub repository

- URL: `https://github.com/FREGOLA-REX/route-fuse`
- Page title: `FREGOLA-REX/route-fuse: RouteFuse: local AI CLI router and automatic provider failover for Codex, Gemini CLI, and Antigravity on macOS.`
- Observed: Public repository, 5 stars, main branch, latest commit `263bd97`, README, topics, release and Pages links.
- Screenshot: `routefuse-egolite-github-20261231.png`

### Product Pages

- URL: `https://fregola-rex.github.io/route-fuse/`
- Page title: `RouteFuse | Local AI CLI router and automatic failover for macOS`
- Observed: product headline, Codex Plan failover, native authentication ownership, cross-CLI event boundary, one-shot failover boundary, recovery statement and links to source, releases and architecture story.
- Screenshot: `routefuse-egolite-pages-20261231.png`

## Three-dimensional review

- Design fit: public pages describe RouteFuse as a local macOS control plane and keep native CLI authentication ownership explicit.
- Correct use: both URLs loaded through Ego Lite, links and page content were visible in the real browser tree.
- Outcome quality: the repository and Pages title, product sentence, support boundary and download/source links are coherent. The page does not claim Gemini full native write/restore support.

## Limitation

This case verifies the public discovery and documentation path. It does not verify a fresh download, macOS Gatekeeper approval or a full first-install flow. Those belong to the installer wave.

### Authenticated local settings

- URL: `http://127.0.0.1:60282/` opened with the local settings bearer token supplied through the URL fragment by the RouteFuse launcher. The token was not printed or stored in evidence.
- Observed after the page settled: `已启用自动路由`, current model `gpt-6.1-terra`, CC Switch linked status, account state rows, API standby rows, model selector, activation, restore and history status.
- Screenshot: `routefuse-egolite-local-settings-20261231.png`

This completes the real browser path from public product discovery to the authenticated local settings surface. No route mutation or credential change was performed during this case.

The local settings screenshot redacts account email labels in the browser DOM before capture. No account identifiers are stored in the screenshot or evidence text.

### Authenticated refresh regression

- Reopened the local settings page with the launcher token, waited for the status to settle, clicked `刷新`, and waited for the next status refresh.
- Before and after the action, the page showed `已启用自动路由` and `当前模型：gpt-6.1-terra`.
- No route, credential, model or history mutation was performed.
- Redacted screenshot: `routefuse-egolite-settings-refresh-20261231.png`

### Unauthenticated local settings boundary

Opening the same local URL without the launcher-provided token did not expose status or account information. The page showed the unauthenticated connection boundary and required the launcher token. This is expected and passed the local credential exposure check.
