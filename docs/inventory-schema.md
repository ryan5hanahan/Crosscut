# T0.7 freeze — inventory schema, scope, owners, signing

Frozen P0 contract for `tools.tsv` and the inventory workflow. Ratifies SPEC §4/§5
into a machine-checkable form and records the owner decisions SPEC leaves open.
`make inventory` (TB.0) enforces the MUST rules below. Changing this file is a
scope change and needs maintainer approval [D3].

## 1. `tools.tsv` columns (frozen order)

Tab-separated, UTF-8, row 1 is the header, data rows sorted by `id`, one tool per row.

| # | column | required | value |
|---|--------|----------|-------|
| 1 | `id` | yes | stable internal slug, `^[a-z0-9][a-z0-9-]*$`, unique, independent of display/RPM name |
| 2 | `tool` | yes | display name |
| 3 | `summary` | yes | one-line description (no tabs) |
| 4 | `upstream` | yes | authoritative upstream URL |
| 5 | `source_refs` | yes | space-separated `source:revision:entry` list (see §3); dedup but keep every mapping |
| 6 | `category` | yes | exactly one of §5 (one value) |
| 7 | `sets` | no | subset of `top,default` (comma list); `top` implies `default`; empty = category/`all` only |
| 8 | `architectures` | yes | subset of `x86_64,aarch64` (comma list) |
| 9 | `status` | yes | `fedora` \| `pkg` \| `equiv` \| `fetch` \| `skip` \| `todo` |
| 10 | `rpm` | cond. | RPM/provider name — required for `fedora`/`pkg`; substitute name for `equiv`; empty for `fetch`/`skip` |
| 11 | `note` | cond. | reason/recipe — required for `equiv`, `fetch`, `skip` (see §2) |
| 12 | `tier` | yes | `core` \| `supported` \| `community` \| `experimental` \| `retired` |
| 13 | `maintainer` | cond. | named owner — required for `core`/`supported` (see §4) |
| 14 | `offline` | yes | `yes` (full offline workflow) \| `no` (needs network to function) \| `optional` |
| 15 | `privileges` | yes | least privilege: `user` \| `netadmin` (cap_net_*) \| `root` \| `special` (+`note`) |
| 16 | `test_id` | yes | id of a registry check in `tests/checks/` (§6), or `none` |

## 2. Consistency rules (MUST — validator rejects on violation) [F6, N9]

- `id` unique; rows sorted by `id`; no malformed/short rows; no unknown enum values.
- `status=fedora|pkg` ⇒ `rpm` non-empty. Fedora providers verified with `dnf repoquery`
  against the pinned target; a missing provider is a validation failure, not a drop.
- `status=equiv` ⇒ `rpm` = named substitute **and** `note` states what it substitutes + evidence ref.
- `status=fetch` ⇒ `note` references a `crosscut-extras` recipe + the **redistribution/licence**
  reason. `fetch` is only for licence blocks, never packaging difficulty [L3].
- `status=skip` ⇒ `note` states the reason.
- `status=todo` ⇒ allowed only during drafting; **a full release allows no `todo`/empty decision**.
  A declared smaller private scope may not suppress failures inside that scope.
- `sets` contains `top` ⇒ must also contain `default`.
- `tier=core|supported` ⇒ `maintainer` non-empty.
- Only `fedora`/`pkg`/`equiv` rows may enter profile/metapackage lists; `fetch`/`skip`/`todo` never do.
- `test_id` other than `none` ⇒ a matching check exists in the registry (§6).

Build/install/functional *results* are never stored here — they live in per-candidate
evidence keyed by id × arch × profile × candidate digest × test revision [SPEC §4].

## 3. Source registry (`source_refs` vocabulary) — frozen prefixes

`source:revision:entry` — `revision` pins the source snapshot (`-` when n/a).

| source | meaning | revision example |
|--------|---------|------------------|
| `kali` | Kali `kali-tools-*` metapackages — primary parity reference | release tag e.g. `2024.4` |
| `parrot` | Parrot OS category layout — `cloud`, `privacy`, automotive [F18, F19] | release tag |
| `pd` | ProjectDiscovery suite [F17] | suite version e.g. `v3` |
| `sans-slingshot` | SANS Slingshot (C2 → `post-exploit`) [F20, F21] | distro version |
| `sans-sift` | SANS SIFT (→ `forensics`) [F20] | distro version |
| `sans-remnux` | SANS REMnux (→ `malware`) [F21] | distro version |
| `fsl` | Fedora Security Lab — reputable spin/COPR to learn from [SPEC §6 ladder] | `45` |
| `req` | direct REQUIREMENTS requirement id, e.g. `req:-:F22` (chisel), `req:-:L3` (Burp) | `-` |

## 4. Support owners — SOLO maintainer (v0)

Private build, one maintainer [D1]. `maintainer=ryan` for every `core`/`supported` row.
`community`/`experimental` rows may be unowned. No other owners, no public support identity
until a publication path is opened [D1]. (Confirmed 2026-12-23: solo maintainer.)

## 5. Personal scope (v0 private integration) [D1, D3]

- All 16 categories (§5) may appear in `default`; `default` is the full reviewed workstation.
- `top` = the minimal daily-driver subset the maintainer commits to supporting offline.
- Initial tiers: only the maintainer's actual daily drivers are `core`/`supported` (owned);
  everything else enters `community`, and opt-in-only tools enter `experimental`.
- `all` = the stable category metapackages, not every catalog entry [SPEC §5].
- This scope is explicitly a **private** integration; reports state the limited scope and
  may not count unsupported entries toward a promised workflow [SPEC §4/§5].

## 6. Test registry boundary

- Registry = `tests/checks/<test_id>.sh`; `tests/smoke.sh` does profile-level presence checks.
- v0 boundary: per-tool functional `test_id`s exist for `core`/`supported` only.
  `community`/`experimental` default to `test_id=none` until promoted.
- Inventory contents are data, never evaluated as shell [SPEC §4, N-series].

## 7. Signing policy [S5, S6, S12]

- **Local/private builds: unsigned repo metadata and images are allowed** [S6] — this is the
  v0 posture; `make repo`/`iso` need no signer.
- **The release path (`candidate`→`promote`) requires** a detached GPG signature + SBOM,
  produced on a host that is **not** the privileged build worker [S12].
- **Release signing key: deferred** — generated at the first publication path, not now [D1].
  Until then no key material exists in-repo; `crosscut-repos` ships the public key only once
  a release key exists. (Confirmed 2026-12-23: defer key generation.)

## 8. Reference hardware, retained inputs, owner actions (T0.7 record)

- **Reference hardware** — aarch64: Apple Silicon Mac via UTM/QEMU (QEMU backend for
  Secure Boot); x86_64: generic UEFI+BIOS PC, built/boot-tested on the x86_64 build host (Intel).
- **Retained inputs** (pinned, in `build/inputs/target.env`): `RELEASEVER=45`; Fedora
  base digests for both arches; kiwi descriptions branch `f44`; builder image
  `crosscut-builder:45-<arch>`.
- **Owner actions** — none pending. Solo maintainer; no hosting account or public
  identity required for private builds [D1].
- **Decision (2026-12-23):** approved as drafted; release signing key deferred to first
  publication.
