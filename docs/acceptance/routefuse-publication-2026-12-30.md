# RouteFuse public publication evidence

Date: 2026-12-30

This record is kept as the publication summary. The beta6-specific test and
asset record is in `routefuse-beta6-publication-20261230.md`.

## Release

- Repository: https://github.com/FREGOLA-REX/route-fuse
- Release: `v0.3.0-beta.6`
- Pages: https://fregola-rex.github.io/route-fuse/
- Architecture page: https://fregola-rex.github.io/route-fuse/why-route-fuse.html
- Search Console property ownership: passed through the existing HTML verification file
- Sitemap submission: accepted by Search Console
- URL Inspection: the root page reports `网址已收录到 Google` and `网页已编入索引`. Ordinary Google search returns the Pages root and architecture page.

## Download verification

The beta6 release assets returned HTTP 200 and match the local build manifest.

- `route-fuse-macos-0.3.0-beta.6.zip` `868e06ae6b9824323db2029cab155ae898c1ba02c4ec2f06325c7179c47051f8`
- `RouteFuse-macOS-0.3.0-beta.6-share.zip` `e55a3d1af03edba28ff7d6af897d87c7438e59e42f099def7afb2d61ca83cb17`
- `CC-Switch-RouteFuse-4.0.34-routefuse0.3.0-beta.6-arm64.zip` `ae80bccdc04f4b8f293b32e592ccf54d8feae41e04e0a3cd37aba08d60a770cd`
- `SHA256SUMS.txt` `9de6f74188629326e7b589f91e9a7d6f4e606d8dec30da254a2056390e80085c`

## Screenshot evidence

The original request screenshot is stored at
`output/search-console-routefuse-index-request-20261230.png`.

The current indexed-state screenshot is recorded in the workspace evidence as
`routefuse-search-console-indexed-20261230.png` with SHA-256
`2281ad0a90a0968a0c9f94804c58e53d9c18c919deac5f62d57a1f5bbf494784`.

## Boundary

The RouteFuse Pages root is indexed. Direct GitHub repository indexing has not
been observed, and search ranking remains asynchronous. The companion remains
ad-hoc signed and not Apple-notarized.
