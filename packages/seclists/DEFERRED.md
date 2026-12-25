# seclists — DEFERRED

Upstream: https://github.com/danielmiessler/SecLists (pinned candidate: 2026.2, 2026-10-27)
License: MIT

## Blocker

SecLists is a ~3.7 GB data corpus (GitHub-reported repository size; the release
tarball is still well over 1 GB compressed, and the installed tree is ~3 GB).

This project's mock build contract requires `Source0` to be a file vendored into
`packages/seclists/` (build/mock-build.sh passes `--sources packages/seclists/`,
and rpmbuild never downloads sources). Vendoring a 1 GB+ tarball into git — and
emitting a 1 GB+ RPM — is the "huge data tree" case the task rules call out:
it bloats the repository and the local repo/ISO far out of proportion to one tool.

A clean `make rpm` is technically possible (no compilation, just unpack+repack),
but committing the source blob to git is not reasonable effort for this repo.

## Recommended alternative

Deliver SecLists **at image-compose time**, not as a git-committed RPM source:

- Fetch the pinned release tarball during the image build and lay it down at
  `/usr/share/seclists` directly in the compose (keeps the blob out of git while
  still shipping it in the image). A tiny data-only RPM can own just the directory
  and a convenience symlink if a package footprint is wanted.
- Or ship a **curated subset** (e.g. common `Discovery/Web-Content`,
  `Passwords/Leaked-Databases/rockyou`, `Usernames`) as a modest RPM, with the full
  corpus available via an on-demand fetch script.
- Or provide it out-of-band via a large-asset store / git-LFS mirror referenced by
  the compose, rather than the package-dir source cache.

The spec itself is trivial (noarch, unpack to `/usr/share/seclists`); the only
blocker is where the multi-GB source is allowed to live.
