# RouteFuse persistent goal

Date: 2026-12-31

## Goal statement

Maintain and release RouteFuse as a trustworthy macOS local AI CLI control plane. The product must preserve native credential and configuration ownership, provide measurable Codex routing and safe pre-output failover, expose honest Gemini and Antigravity boundaries, and remain discoverable through evidence-based open-source promotion.

The goal stays active across test waves. A report is an intermediate checkpoint unless every applicable gate is closed or has a recorded external blocker with a reproducible receipt.

## Product outcome

A developer can install RouteFuse, inspect the local state, run Codex through the RouteFuse control plane, use a real persistent Plan path, observe a provider failure and safe pre-output rotation, recover without replaying text or tool side effects, and restore the original configuration. Cross-CLI adapters expose only capabilities supported by real native protocols. Public pages and release material match the measured capability matrix.

## Three acceptance dimensions

Every case is reviewed through all three dimensions.

- **D1 Design fit** checks ownership, state boundaries, capability declarations, security policy, failure semantics and extensibility.
- **D2 Correct use** checks the real entry point, user action, local service, native CLI, provider, permissions, receipt path and cleanup.
- **D3 Outcome quality** checks the actual model result, provider choice, context boundary, event fidelity, latency, user-visible status, redaction, recovery and side-effect safety.

A case closes only when D1, D2 and D3 are all supported by evidence.

## Completion gates

### G1 Engineering gate

- `pytest` passes with warnings treated as failures.
- Source-only audit passes with no credential, private-path or generated-file leakage.
- Compile, import and diff checks pass.
- Codex real completion, persistent Plan, quality matrix, multimodal path and real interruption path pass.
- Antigravity real stream path and cross-CLI failover pass.
- Gemini native auth and failure boundary are explicit.
- Pre-output 401/429 rotation is bounded and tested.
- Partial output and tool side effects never replay automatically.
- Service, scheduler, CC Switch and installer smoke pass.
- Ego Lite verifies public pages and authenticated local settings.

### G2 Provider and platform gate

- Gemini succeeds in a supported Cloud or Enterprise native environment, or remains explicitly blocked with current remediation evidence.
- Natural quota depletion, reset and return-to-preferred-provider are measured when the provider exposes the required state.
- Antigravity and Gemini route write, restore and tool-call receipts pass only when their native public protocols provide a stable reversible owner.
- Fresh-machine install, Developer ID signing, notarization and first-launch behavior pass when the Apple prerequisites are available.
- Independent-machine and external-user evidence is collected without converting local fixtures into cohort claims.

### G3 Growth gate

- README, product Pages, release notes, setup guide, verification docs and capability matrix agree.
- GitHub repository and Pages remain reachable with current release links and checksums.
- Search Console, sitemap, robots and IndexNow receipts are current.
- Each public post uses one canonical URL and only accepted claims.
- Channel blockers such as login, CAPTCHA or OAuth are recorded instead of bypassed.
- Track impressions, queries, clicks, downloads, installs, issues, contributors and repeat use.

## Operating loop

1. Select the next open ledger batch by risk and user value.
2. Run module, link and cross-module cases through real entry points.
3. Record the observed path, result quality, screenshots and receipt before repair.
4. Classify the root cause as design, owner, implementation, environment, upstream or test gap.
5. Repair the owning layer once. Remove duplicate logic and stale artifacts in the same change.
6. Re-run the original failing case, an adjacent corner case and the affected regression batch.
7. Run source audit, cleanup and process checks.
8. Update the convergence ledger and public claims.
9. Publish only when the applicable gate is closed.
10. Continue to the next open batch.

## Evidence contract

Every case records a stable ID, batch, commit, host and CLI versions, real or fixture classification, authorization scope, redacted request summary, provider class, event sequence, result quality, screenshot path when relevant, failure root cause, fix, retest command, retest result and remaining limitation.

Credentials, raw prompts, raw model responses, private paths, account identifiers and raw provider headers never enter public receipts.

## Current baseline

- Engineering gate: substantially passed for the current macOS beta path.
- Unit tests: 42/42.
- Public source audit: 135 worktree files (credentials, private paths, stale handles, unrelated project refs, and internal model codenames rejected).
- Engine pin: CLIProxyAPI `8.1.43` (`oauth.providers.codex.stream-bootstrap-buffering: true`), verified across 10/10 smoke suites and real 4-key API rotation.
- Real Codex, Antigravity, persistent Plan, multimodal, SSE bootstrap retry-boundary, and interruption evidence: recorded.
- API-only Codex continuation: rotated through all 4 configured keys; key 4 blocked externally by OpenAI's monthly API Credits benefit org policy (non-Codex `/v1/responses` succeeds with HTTP 200).
- Gemini success provider: blocked by upstream personal Code Assist deprecation (`0.74.1` is latest on npm). Remediation updated to cover `agy`, `GEMINI_API_KEY`, or Cloud/Enterprise project.
- Natural quota reset: open provider-dependent case.
- Native cross-CLI route write and restore: intentionally refused pending a stable public protocol.
- Developer ID and notarization: blocked by zero local identities, Command Line Tools only and missing notary credentials.
- Growth: README badges, bilingual EN/ZH local UI, `1200×630` `site/og-image.png`, updated `docs/hero.svg`, and 35s GIF / 42s 1080p MP4 demo prepared locally (not pushed).

## Stop rule

Do not declare the whole goal complete while an applicable gate is open. Keep engineering work moving on all non-blocked cases, preserve honest blocked receipts, and never replace an external prerequisite with a fixture or a claim.
