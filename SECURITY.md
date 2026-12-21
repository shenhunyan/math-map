# Security Policy

This project is a set of static HTML pages and a small read-only Python package.
It has no server, no login, no database, and no network requests at runtime.

## Supported versions

The latest release on `main` receives fixes. Older tags are kept for record only.

## Reporting a vulnerability

If you find something that turns a page or the package into a security problem
for its user — for example a script that makes an unexpected network request, a
supply-chain issue in the build or release scripts, or a path traversal in
`mathmap` — please do not open a public issue first.

Report it privately through GitHub's
[Report a vulnerability](https://github.com/shenhunyan/math-map/security/advisories/new)
(Security → Report a vulnerability), or contact the maintainer through the
address on the GitHub profile.

Please include the file, the version, and what you observed. A fix and a short
note in `CHANGELOG.md` follow once the report is confirmed.

## Scope

In scope: `math-map.html`, `index.html`, the three tool pages, `mathmap/`,
`build_single.py`, `pack_tool.py`, `release.py`, `sync_defs.py`.

Out of scope: content disagreements (a wrong prerequisite edge or a disputed
classification belong in a normal issue), third-party browsers, and the hosting
platform.
