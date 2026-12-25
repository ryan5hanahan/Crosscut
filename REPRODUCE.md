# Reproducing crosscut

crosscut is built for **pinned-input reproducibility**: a clean clone plus the
pinned upstream inputs rebuilds an **equivalent** system (same tools, versions,
configuration, posture). Bit-for-bit identical images are *not* a goal — a
dnf/kiwi image embeds timestamps, build ordering and signatures that vary per
run. What is guaranteed is that every input crosscut *controls* is pinned.

## What is pinned

| Input | How it's pinned |
|-------|-----------------|
| Builder base image | Fedora base **digest** (`FEDORA_BASE_DIGEST_*` in `build/inputs/target.env`; `make builder`). |
| Vendored tool sources (106) | `inventory/SOURCES.tsv` — exact URL + **sha256** per tool. `make fetch-sources` downloads + verifies each (fail-closed). |
| Catalog | `tools.tsv` is regenerated from `inventory/raw/` (per-source pinned revisions, see the merge report) + `inventory/decisions.*`. |
| kiwi image descriptions | `DESC_PIN` commit in `image/build-crosscut-appliance.sh` (the upstream branch HEAD moves; we lock a commit). |
| Optional Extras | `packages/crosscut-extras/extras.d/*.conf` — each pinned by sha256, GPG fingerprint, or minisign pubkey. |

## Steps (on a host of the target architecture)

Builds run inside a pinned Fedora builder container; the host needs only
`podman`+`make` (Apple-Silicon, podman machine **rootful**) or `docker`+`make`
(x86_64, e.g. via colima). **There is no cross-build** — build each arch on a
matching host.

```sh
make builder          # 1. build the pinned Fedora builder container for this arch
make fetch-sources    # 2. download all vendored sources at pinned sha256 -> packages/
make inventory        # 3. (optional) validate the catalog
make repo             # 4. build every package into out/repo/<arch> (mock + createrepo_c)
image/build-crosscut-appliance.sh   # 5. aarch64 disk appliance (uses out/repo/aarch64)
# image/build-liveiso.sh            #    x86_64 live ISO (run on an x86_64 host)
```

`make fetch-sources` is idempotent: already-present files whose sha256 matches the
pin are left alone, and any download whose hash does not match the pin is rejected.

## The one input we do NOT fully pin (and how to)

At image-compose time, the ~300 Fedora-packaged tools and the base system are
pulled from the **live Fedora mirror** (`fedora.repo` / `fedora-updates.repo` use
metalink → current packages). So two builds weeks apart will differ in Fedora
package *patch* levels, even though everything crosscut authors is pinned. This is
the normal trade-off for a Fedora-based distro (Kali/Parrot float the same way).

For stronger reproducibility, point those repos at a **date-stamped Fedora
snapshot** (e.g. a `snapshot.fedoraproject.org`-style mirror or a locally frozen
mirror) and set `metadata_expire` accordingly, so the exact Fedora RPM set is
fixed. That is a deliberate opt-in, not the default.

## Verifying a build

Each image build captures qemu serial evidence under
`out/appliance/<arch>-crosscut/` (0 non-loopback listeners, dnf repolist, menu
structure, etc.). `make inventory` validates the catalog. `make fetch-sources`
self-verifies every source against its pin.
