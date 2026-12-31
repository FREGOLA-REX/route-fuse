# RouteFuse beta6 publication evidence

Date: 2026-12-30

## Release

- Repository: https://github.com/FREGOLA-REX/route-fuse
- Release: `v0.3.0-beta.6`
- Release title: `RouteFuse 0.3.0-beta.6 | No-replay failover`
- Latest release asset URLs all returned HTTP 200.

## Build and test gate

- 42 Router unit tests passed.
- 133 indexed source files passed the credential and private-path audit.
- Native plugin installer smoke passed, including native plugin and skill discovery and writer-lease handling.
- The no-replay regression proves that a failed attempt which emitted model text stops automatic replay and emits `partial_output_no_retry`.
- Real Codex `cross-auto-run` returned `OK`.
- Real Gemini → Antigravity automatic failover preserved the Gemini `auth` failure and completed on Antigravity.

## Asset hashes

- `route-fuse-macos-0.3.0-beta.6.zip` `868e06ae6b9824323db2029cab155ae898c1ba02c4ec2f06325c7179c47051f8`
- `RouteFuse-macOS-0.3.0-beta.6-share.zip` `e55a3d1af03edba28ff7d6af897d87c7438e59e42f099def7afb2d61ca83cb17`
- `CC-Switch-RouteFuse-4.0.34-routefuse0.3.0-beta.6-arm64.zip` `ae80bccdc04f4b8f293b32e592ccf54d8feae41e04e0a3cd37aba08d60a770cd`
- `SHA256SUMS.txt` `9de6f74188629326e7b589f91e9a7d6f4e606d8dec30da254a2056390e80085c`

## Boundary

The companion is ad-hoc signed and not Apple-notarized. Gemini personal-account authentication and native route write/restore receipts remain client-owned boundaries.
