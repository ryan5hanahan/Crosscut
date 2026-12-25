# Technical Spec

Implements [REQUIREMENTS.md](REQUIREMENTS.md). [WORKPLAN.md](WORKPLAN.md) assigns the checks. This is the target architecture, not a report of builds already performed.

## 1. Architecture in one paragraph

The distribution has three layers on stock Fedora: a repository of source-built project RPMs and metapackages, opt-in configuration RPMs, and image descriptions. Installing a software set on existing Fedora must not install distribution branding, system defaults or a new desktop. The ISO selects these explicitly. OCI and ISO builds consume the same frozen package inputs but have different manifests. Keep configuration in RPMs except for image-specific boot and storage behavior [F4, F5, F9, N5].

**Operating model:** one owner, one local build environment and a private artifact store. A personal profile selects the desired software, outputs, boot modes and actual hardware. Roles describe responsibilities, not staffing. The normal path ends with a signed local release and an update rehearsal. Hosted infrastructure and outward publication are never dependencies of that path [F35, N16].

```
tools.tsv + pinned sources -> profile manifests, metapackages, catalog, tests
project source RPMs + config RPMs -> local repository -> private builds
approved signed snapshot + pinned Fedora inputs -> ISO, OCI, DNF clients
optional vendor downloads -> crosscut-extras only, with user consent
```

## 2. Repository layout

One repository. A owns shared build contracts, B owns inventory merges and G owns independent checks. Other owners are listed in the workplan. The following are planned build inputs and outputs.

```
Makefile                 # NAME, RELEASEVER; targets below
tools.tsv                # catalog and source mappings, not executable checks
build/inputs/            # target, immutable sources, snapshots and builder lock
profiles/                # reviewed software selection and image-only additions
build/Containerfile      # Fedora build environment (kiwi, rpmbuild, mock, qemu)
packages/
  crosscut-tools/         # generator script + generated metapackage spec
  crosscut-repos/         # repository definitions and public keys; no branding
  crosscut-release/       # release/branding RPM (wraps generic-release)
  crosscut-defaults/      # presets, firewalld zone, skel, sysctl
  crosscut-menu/          # XDG menu + .directory files
  crosscut-extras/        # post-install fetch script, per-tool recipes, check.sh
  <tool>/                # one dir per gap tool: <tool>.spec, sources, README if non-obvious
image/
  crosscut.kiwi           # live profile and distinct boot choices if kiwi wins
  config.sh              # only what cannot be an RPM
container/Containerfile  # the shipped OCI image
tests/
  smoke.sh               # profile-aware presence checks
  checks/                # reviewed functional checks keyed by test ID
  boot-test.sh           # firmware, desktop and posture evidence
  lifecycle/             # disposable install, upgrade and recovery guests
  field/                 # instrumented disposable disks and offline fixtures
out/                     # generated repo, manifests, artifacts and gate evidence
tests/automation/        # local orchestration checks; no hosted runner required
docs/
```

### Make targets (the whole interface)

| Target | Does |
|---|---|
| `make help` | List supported targets, required inputs and local versus release behavior |
| `make inventory` | Validate mappings and profile rules; emit expected manifests and coverage gaps |
| `make builder` | Build the build-environment container |
| `make srpm PKG=x` / `make rpm PKG=x` | Build one package locally with mock |
| `make repo` | Build project packages and assemble the private development repository in `out/repo/` |
| `make spec` | Generate metapackages from the validated inventory and profiles |
| `make container` | Compose the `top` OCI image; CI also composes `default` |
| `make iso` | Resolve builder, inventory, packages and repository; compose live ISO and record its inputs |
| `make test` | Test inventory and both container profiles against their respective manifests |
| `make test-iso` | Boot BIOS and Secure Boot guests, verify the live profile and posture |
| `make test-lifecycle` | Run disposable disk installation, update, recovery and supported upgrade checks |
| `make test-field` | Run offline, evidence-device and persistence scenarios on disposable media |
| `make candidate` | Run the local private pipeline for the recorded profile; produce a candidate and gate report, not a public release |
| `make promote DIGEST=…` | Verify the requested manifest and gate report, then select that immutable snapshot locally without rebuilding or changing a running OS |

The host bootstraps the builder with Podman; builds run in an isolated Fedora Linux environment. Limit loop-device privileges to the disposable image worker, never a signing host. Other hosts need a suitable Linux VM. `make iso` defaults to a private local build and needs no project service. Candidate composition instead receives a frozen, verified snapshot; a missing signature or snapshot is fatal, never a reason to fall back to `out/repo/` [N1, N5, S5].

### 2.1 Local automation [N2, N16]

The owner sets the target, personal profile, allowed sources, local signing policy, retention and reference hardware once. A local timer or the owner invokes `make candidate` on the Linux worker. Use the same Make targets for scheduled and interactive runs. No remote repository, push event, registry login or background service is required for an on-demand build.

1. Lock the output store against concurrent writers. Identify the run by a source snapshot digest, resolved input lock, profile and test revision. Record a commit if available; a clean local source snapshot is sufficient. Check space and prerequisites before composing anything.
2. Validate inventory and scope, verify inputs, generate manifests, build and sign as in §10. Reuse verified caches for development only. Changed inputs invalidate dependent results. Keep new upstream versions and advisory reports separate from the pinned build; do not silently change the lock.
3. Exercise the applicable G1–G5 checks in disposable guests. Automate log collection, signature checks, inventory differences, SELinux triage and comparison with the last accepted run. Real hardware and manual checks remain pending until evidence for the candidate exists. An absent signer or mandatory result is a blocked run, not an interactive prompt or a pass.
4. Write a local machine-readable report and short summary containing the digest, scope, inputs changed, per-gate pass/fail/blocked/out-of-scope results, diagnostics and next owner action. Return nonzero for any failed or blocked required gate. Never upload artifacts or logs. Clean only disposable work areas, not retained releases, recovery inputs or evidence.
5. `make promote` verifies the exact signed manifest and matching gate evidence, then atomically switches the local current selection while retaining the previous known-good snapshot. Repeating the same selection is harmless. If interrupted, neither a partial candidate nor an unverified update may replace the last good release. Promotion is not installation, physical-media writing or publication.

## 3. Image build

**Preferred tool: kiwi-ng**, starting from Fedora's `fedora-kiwi-descriptions` Xfce live profile. Reuse upstream boot and installer integration, then qualify the branded result independently.

> **Assumption to verify in task T0.3:** that the Xfce live profile in `fedora-kiwi-descriptions` is current for the target `RELEASEVER` and buildable outside Koji. Fallback if not: kickstart + `livemedia-creator` based on `fedora-live-xfce.ks` and the Security Lab kickstart. The rest of this spec is unaffected by which one wins — both consume a package list and a repo.

- Pin stable Fedora `RELEASEVER`, the target arch (x86_64 release, aarch64 local — see §3.2), builder and upstream profile revision before resolving packages [N3]. Use traditional mutable Fedora. Compare an Atomic/bootc feasibility build for upgrade, rollback, user-data preservation and operational cost; do not maintain a second edition without a separate decision [F14].
- Keep Fedora repository package verification enabled. Only disposable development builds may use an unsigned local source. Test rehearsals, private releases and public compositions require verified packages and metadata. Never embed build paths, signing secrets or development overrides in a release [S5, S10].
- The full live profile selects upstream Xfce, Anaconda, `crosscut-release`, `crosscut-defaults`, `crosscut-menu`, `crosscut-extras` and `crosscut-tools-default`. Personal selections are explicit and diffed against that profile. Include `crosscut-repos` for signed updates, with the local source disabled when not requested. Generate package lists, menu expectations and tests from the selected profile [F2, F3, F15, F16, F35].
- Distribution images replace `fedora-release*` and `fedora-logos*` with generic identity packages. Retain stock signed shim, bootloader and kernel. Verify the active Secure Boot state on live and installed UEFI systems; test BIOS separately [F1, L1].
- Record ISO and written layout sizes in bytes. Test on the measured reference medium, with space for partitioning and encrypted persistence accounted separately. The 5 GB goal is not the hard media limit [N4].

### 3.1 Session and storage boundaries

| Mode | Storage and network contract |
|---|---|
| Ephemeral live | Default transient overlay. Never unlock or adopt existing persistence automatically. Show session mode and the consequence of rebooting. |
| Persistent live | Explicit opt-in and unlock of a dedicated LUKS volume. Qualify upstream overlay support for the pinned release. Show remaining space, warn before exhaustion, preserve existing data when full and document read-only recovery, migration and confirmed removal [F10, F25]. |
| Forensic live | Select at boot, before device discovery. Disable automatic networking and persistence. Prevent automatic mounting, swap, repair, journal replay, indexing and thumbnail generation on evidence, including hot-plug. Keep work in memory until the user identifies a separate output volume [F24]. |
| Installed | Anaconda offers LUKS and an ordinary user. No live credentials or automatic login survive installation. Preserve previous working kernels and document rescue, encrypted unlock and configuration restoration [F2, F27, S4]. |

Treat all non-system media in forensic mode as potential evidence until explicitly identified as working storage. Never put case records or temporary files on evidence. Export identifiers, hashes, UTC times and handling history to the working volume. Publish tested device and filesystem limits and when a hardware write blocker is required. Software alone is not a universal preservation guarantee [S16].

### 3.2 Architectures

Two first-class targets, pinned in `build/inputs/target.env` (§2) and selected by `ARCH`:

| Target | Role | Boot / firmware | Built on | Deliverables |
|---|---|---|---|---|
| `x86_64` | Release / hardware: Kali-parity pentest, PC hardware, x86-only and GPU/RF/Windows-detonation work | UEFI + BIOS; Secure Boot via stock signed shim/grub/kernel | An x86_64 host (an x86_64 host); emulation on Apple Silicon is a slow fallback | Hybrid live ISO [F1] + installed system |
| `aarch64` | Owner's local workstation + VM appliance on Apple Silicon | UEFI only (no BIOS); `edk2-aarch64` (AAVMF) firmware; Secure Boot via signed `shim-signed-aa64` + `grub2-efi-aa64`, and only under UTM's **QEMU backend** (Apple Virtualization has no Secure Boot/TPM) | This aarch64 host, natively | qcow2/raw disk appliance (primary, F34) + aarch64 live ISO for install/recovery [F12] |

Both arches use the same arch-parametric kiwi profiles: Fedora's `fedora-kiwi-descriptions` `Xfce-Live` (ISO) and `Xfce-Disk` (disk) carry per-arch `<preferences>` and resolve by build-host arch (verified on f43/f44/rawhide; F45 tracks rawhide's layout). The Fedora wrapper picks arch from the build host rather than a flag, so the aarch64 image is composed on an aarch64 host. Watch the ~2 GB ceiling Fedora's own Xfce aarch64 live ISO has hit (Bugzilla #2352682, #2360057): a tool-laden aarch64 live ISO will likely exceed it — a second reason the disk appliance is the aarch64 primary. x86_64 keeps the ≤ 5 GB ISO goal [N4].

## 4. `tools.tsv` — the contract between workstreams

`tools.tsv` is tab-separated, sorted by unique stable `id`. B merges catalog changes. Keep changing build results in per-candidate evidence, not handwritten status flags. Reject malformed rows, duplicate IDs, unknown references and inconsistent field combinations [F6, N9].

| Fields | Contract |
|---|---|
| `id`, `tool`, `summary`, `upstream` | Stable internal ID independent of display name and RPM, description and authoritative upstream |
| `source_refs` | One or more source, revision and entry identifiers, including direct requirement IDs. Preserve all mappings after deduplication. |
| `category`, `sets`, `architectures` | Category from §5, explicit `top` or `default` membership and supported architectures |
| `status`, `rpm`, `note` | Delivery decision: `fedora`, `pkg`, `equiv`, `fetch`, `skip` or unresolved `todo`. Require RPM for installed entries, named substitute for `equiv`, and reasons for substitutions, skips and external recipes. |
| `tier`, `maintainer` | `core`, `supported`, `community`, `experimental` or `retired`. Core and supported require a named owner. |
| `offline`, `privileges`, `test_id` | Connectivity limits, least privilege needed and an identifier from a reviewed test registry. Never evaluate inventory contents as shell commands. |

`pkg` means planned delivery, not proof. Record resolution, build, installation and functional results separately by catalog ID, target architecture, profile, candidate digest and test revision. Verify Fedora providers with `dnf repoquery` against the pinned target. A missing result is unverified. `fetch` is only for documented redistribution restrictions, never packaging difficulty; test recipes separately under §7.1.

Compare pinned source entries and explicit requirements to the mapped IDs, not raw row counts. Report unmapped input, exclusions, unmet mandatory inclusions and unverified selections separately. A named equivalent needs evidence of equivalent behavior. Full releases allow no empty or `todo` decisions. Private integration may declare a smaller scope but cannot suppress failures inside that scope.

## 5. Categories and metapackages [F4, F8]

One category list drives metapackage names and menu folders:

`recon` · `vuln` · `web` · `passwords` · `wireless` · `exploit` · `c2` · `sniff-spoof` · `post-exploit` · `forensics` · `reversing` · `crypto-stego` · `reporting` · `hardware` · `cloud` · `privacy` · `malware`

`malware` (static/dynamic malware analysis) comes from REMnux; SIFT's tools land in `forensics`. `c2` (command-and-control frameworks — sliver, mythic, merlin, covenant, empire, etc.) is a dedicated crosscut category broken out of Slingshot's `post-exploit` grouping [F21], assigned via `category=` decision overlays. C2 frameworks and malware-analysis tools are the likeliest to hit SELinux denials and antivirus-style packaging problems — expect more `note` entries there.

`hardware` includes NFC/RFID, SDR and automotive/CAN (Parrot splits automotive out; too few tools to justify its own category here). `cloud` and `privacy` come from Parrot's layout [F18, F19]. Parrot's `ai` category currently holds a single tool and is not adopted.

`packages/crosscut-tools/gen.sh` emits one spec with noarch, dependency-only subpackages. `top` is a subset of `default`; both require supported offline workflows. `all` requires the stable category packages, not every catalog entry. Only eligible `fedora`, `pkg` and `equiv` providers enter the package lists. Fail validation rather than silently dropping a required provider. The reviewed selection is the test expectation; never infer it by listing what happened to install [F4].

Core applications block release on functional failure. Supported entries require an owner, tested installation and relevant checks. Community entries carry explicit support limits; experimental entries require opt-in outside stable profiles. Retired entries retain the last supported version, reason and migration guidance. Never count an unsupported entry toward a promised workflow. A tier change cannot override mandatory requirements.

Derive versions from `RELEASEVER` and a recorded monotonic release revision. Bump for inventory or profile changes; do not read the rebuild clock.

## 6. Gap packaging and the local repo [F7, S6, L3, L4]

- One directory per tool under `packages/`, standard Fedora packaging guidelines for the language (Python/Go/Rust/Ruby macros), written so it could be submitted to Fedora proper later.
- Pin upstream source archives and all bundled source dependencies with checksums. No prebuilt project payloads or opaque fallback images. Record source origin, verification, owner and review date for any packaging-policy exception; exceptions cannot waive S6. Vendor downloads are outside project artifacts [S9].
- Resolve inputs before the build. Use disposable mock workers for clean target chroots and ordered dependency builds. Keep SRPMs, logs and binary RPMs. `make repo` runs `createrepo_c` on the private output. Final publication metadata must be generated again **after** signing, per §10.
- Specs stay COPR-compatible (plain spec + sources per directory) so moving to hosted builds later is configuration, not rework [F16].
- **Order of preference for a missing tool:** already in Fedora under another name → in Fedora Security Lab/another reputable COPR we can learn from → package it → mark `equiv` → mark `skip`. (`fetch` is not on this ladder — it is only for licence blocks.) Packaging is the expensive option; exhaust the cheap ones first.
- For large dependency trees, time-box source feasibility in TD.0. Escalate a blocker with its evidence; do not silently substitute a vendor binary or container. Only a maintainer can approve a scope change. A mandatory inclusion remains unmet until resolved.
  - Burp Suite and other tools whose licence blocks redistribution: `fetch`, with a `crosscut-extras` recipe (§7.1) [L3, F15].
  - Wordlists [F11]: data-only noarch package, licence checked per list.
  - ProjectDiscovery suite [F17]. Checked against packages.fedoraproject.org on 2026-12-22 (re-verify with `dnf repoquery` in TB.2):
    - Already in Fedora: nuclei, subfinder, naabu, dnsx, asnmap, shuffledns, chaos-client → `fedora`.
    - Not in Fedora: httpx, katana, tlsx, uncover, interactsh, cdncheck, mapcidr, alterx, notify, proxify, cvemap → `pkg`. All Go and MIT-licensed, so one spec pattern (upstream tag + vendored module tarball) covers the batch; Fedora's existing nuclei/naabu specs are the template.
    - httpx: package and binary named `httpx-toolkit` (Kali's convention) because Fedora's `python3-httpx` provides an HTTP client CLI that likely owns `/usr/bin/httpx` — confirm the file list, keep the rename either way to avoid confusion.
    - Version data snapshots independently and record checksums. Keep user updates separate from the immutable release record.

## 7. Config RPMs

| Package | Contents |
|---|---|
| `crosscut-repos` | Repository definitions and public verification keys only. Check bootstrap fingerprints against the owner's trusted copy or independently published information. The private local source is disabled by default; enable only for an explicit update from mounted media. Require package and metadata checks. No branding or defaults [F5, F16, F35]. |
| `crosscut-release` | Distribution image identity only: `generic-release`, `generic-logos`, `os-release` overrides (`ID=crosscut`, `ID_LIKE=fedora`) and theme [L1, L2]. |
| `crosscut-defaults` | Systemd service and socket presets, default-deny inbound firewalld policy, shell defaults and capture permissions. Ship a NetworkManager drop-in (`/etc/NetworkManager/conf.d/00-crosscut-mac-random.conf`) that randomizes the MAC per connection for Wi-Fi (`wifi.cloned-mac-address=random`, `wifi.scan-rand-mac-address=yes`) and Ethernet (`ethernet.cloned-mac-address=random`) so an operator on the client's network does not burn the real hardware MAC; overridable per-connection when a captive portal or DHCP reservation needs the stable address. Ship `crosscut-fw` as the opt-in, runtime-only toggle that opens inbound ports for offensive work (reverse-shell/C2 callbacks, payload-delivery servers) — `status`/`listen`/`offense`/`lockdown`, plus `with <ports\|offense> -- <cmd>` which opens ports, runs a tool and reverts exactly those on exit — leaving the persisted default-DROP posture unchanged so a reboot restores it. C2/exploitation launchers use it automatically (Metasploit/Merlin/Empire wrap with `with` for auto open+revert; labs/Mythic/WRAITH open on start and revert on stop/reboot). Use narrow reviewed SELinux policy only when justified. Verify resulting state, not just presets [S1–S3, S7]. |
| `crosscut-menu` | XDG categories, launchers, searchable summaries and local help from the profile and catalog. Show available versus installed, privilege and connectivity requirements, support tier and a single consent-based extras entry. Never advertise a missing executable as installed [F8, F26]. |

Retain the upstream local-only live account only after verifying non-root use, sudo and no remote login path. Verify installed credentials independently. On stock Fedora, installing or removing a software set must not pull in image-only configuration or change identity, desktop, enabled services or firewall policy [S4, F5].

Use Xfce and local help rather than a new desktop or management GUI. Include keyboard-accessible installation and rescue guidance, visible focus, contrast and scaling checks. Optional first-run guidance is local and requires neither registration nor telemetry. Qualify localized keyboards, fonts and essential help before advertising a language [F29, N12, N14].

Document trust boundaries for untrusted files and any isolated environment. Test with benign fixtures and a separate private file that must remain inaccessible. Do not describe a normal desktop application as isolated without such evidence [S15]. Optional diagnostics require preview, redaction and explicit sharing. Keep exported settings free of secrets and case manifests free of evidence; test restoration independently [F31, F32, F33].

### 7.1 `crosscut-extras` — licence-blocked tools [F15, S9, L3]

One bash script plus one recipe file per tool, shipped as the `crosscut-extras` RPM (in the default image).

```
crosscut-extras list              # tools available, installed or not
crosscut-extras info <tool>       # what it is, vendor, licence link, what will be downloaded
crosscut-extras install <tool>    # prompt for licence acceptance, fetch, verify, install
crosscut-extras remove <tool>
```

Recipes live in `/usr/share/crosscut/extras.d/<tool>.conf` — plain `KEY=value` shell files: `NAME`, `VENDOR`, `LICENSE_URL`, `METHOD`, plus the method's fields. Methods, in order of preference:

| Method | How | Verification | Updates |
|---|---|---|---|
| `repo` | Install the vendor's own dnf repo file and `dnf install` the package | Vendor GPG key shipped in our RPM, fingerprint pinned in the recipe; `gpgcheck=1` | Through normal `dnf upgrade` |
| `archive` | Download a pinned versioned URL over HTTPS, install under `/opt/<tool>` with a `.desktop` launcher. `ARCHIVE_FORMAT=7z` unpacks `.7z` (7zip in the base image), with an optional `ARCHIVE_PASSWORD` for AV-locked archives. A `BIN_NAME` recipe auto-symlinks the extracted binary onto `/usr/local/bin` so CLI-tool Extras land on PATH; a bare-`.jar` tool's `JAR_WRAPPER` field instead writes a `/usr/local/bin` wrapper running `java -jar <jar>` (apktool) | Pinned SHA256 in the recipe | New recipe version in a `crosscut-extras` update; user re-runs `install` |
| `script` | Run a crosscut-shipped installer to build from source where upstream ships no artifact for the arch | The installer pins its own sources (commit/version) | New installer in a `crosscut-extras` update |

Behaviour:
- Never runs on its own — not at first boot, not from the installer. The menu has one "Install extra tools" entry that opens a terminal on `crosscut-extras list`.
- `install` prints the vendor, URL, size and licence link, then requires typed confirmation. `--accept-license` exists for scripted use and is recorded in the output.
- Fails closed: any signature/checksum mismatch aborts before anything is executed or installed.
- Asks for root only for the install step, not the download.
- A new method is added only when a real tool needs it.
- An `archive` recipe may install a source tree plus a dedicated menu launcher rather than a single binary. **WRAITH-ESP** (a browser-hooking framework / BeEF successor; ryan5hanahan's fork of Arcanum-Sec/wraith, Apache-2.0) is the C2 example: the recipe (pinned to a commit archive + SHA256, no upstream release yet) drops the source in `/opt/wraith-esp`, and the `Crosscut ▸ C2 ▸ WRAITH-ESP` launcher (`crosscut-wraith`) copies it to `$HOME`, bridges its `docker compose` to rootless **podman**, and runs its interactive `setup.sh`. Authorized testing only.
- C2 frameworks generally arrive as Extras + launchers under **Crosscut ▸ C2**, not as RPMs (the catalog's `c2` `pkg` rows are mappings, not builds): Sliver (minisign-verified), **Merlin** (pinned v2.2.2 server binaries via the `7z`/`ARCHIVE_PASSWORD` path; `crosscut-merlin`), **Mythic** (pinned v3.4.0.5 source; `crosscut-mythic` builds `mythic-cli` in a container and runs it via rootless podman), **PowerShell Empire** (`bcsecurity/empire` image pinned by digest, rootless podman; `crosscut-empire`) serving the **Starkiller** GUI (`crosscut-starkiller` → the served web UI at `localhost:1337` — Starkiller ships no standalone binary), and **Metasploit** below. **Havoc** is deferred (no releases; source-build only).
- **Metasploit is arch-aware** and is why the `script` method exists: Rapid7 publishes no aarch64 package/container/binary, so the recipe uses the signed `repo` method on x86_64 and the `script` method on aarch64, running the shipped `install-metasploit.sh` — it compiles Ruby 3.4.13 with `ruby-build` into a private prefix (Fedora's system Ruby can't build MSF's pinned gems), clones MSF at a pinned commit, `bundle install`s, and installs `msfconsole`/`msfvenom`/`msfdb` wrappers on PATH. This is the general rule for any tool lacking an upstream ARM64 artifact (see §3.2): build it from source on aarch64.

Known ceiling: `archive` checksums go stale when a vendor withdraws an old version. `packages/crosscut-extras/check.sh` (nightly) re-fetches every recipe and fails when a URL or checksum no longer matches.

### 7.2 Worked recipe: Burp Suite (verified 2026-12-22)

Burp is the model `fetch` case and the first recipe to implement [TE.4].

- **One installer for both editions.** Edition is set only by whether a Pro licence key is supplied; Community runs the same binary with no key — the recipe downloads one artifact.
- **Public, unauthenticated, version-pinnable URL** (`method: archive`):
  `https://portswigger.net/burp/releases/download?product=desktop&version={version}&type={type}`
  — `type=Linux` (x86_64 `.sh`), `type=LinuxArm64` (aarch64 `.sh`), `type=Jar` (arch-independent). Select by `uname -m`. The param is `product=desktop`; `product=community` is a dead end.
- **Verification: pinned SHA256** (PortSwigger publishes no GPG signatures). SHA256 per file is served machine-readably via `POST https://portswigger.net/api/widgets/headless` body `[{"widgetId":"burp-downloads","parameters":{}}]` → JSON `{Version, Files:[{Type, Sha256}]}`. Pin the SHA256 in the recipe; optionally cross-check the API over HTTPS. Fail closed on mismatch [S9].
- **Pro activation is GUI-bound** — no documented headless path. The script installs the binary and, given a Pro key, drops the key file, then tells the user to launch Burp once and activate interactively. Community installs fully unattended.
- **Redistribution is forbidden** by both EULAs, so the user must fetch it; crosscut never ships or caches the installer [L3].

## 8. Container image [F9]

Pin the Fedora base by digest. Compose the shipped `top` and CI `default` images from their own manifests. Use the same release inputs as the ISO, with generic distribution identity but no workstation defaults, live credentials or installer. A build-time bind mount is **not** a runtime repository.

- Private release: use a read-only signed snapshot at `/repo` with a transaction-scoped DNF source and trusted key. Test expansion from a new `top` container. An unsigned exception is restricted to a disposable development transaction and never baked into an image.
- Store the image, version and signed digest locally. Exercise both OCI profiles per change. Qualify optional VM appliances from the same inputs, with separate boot and recovery evidence [N2, F34].
- Only for public distribution: verify expansion via the published channel without a mount and point `latest` only at the approved stable digest.

## 9. Testing

Write results under `out/` with candidate digest, profile, architecture, firmware, test revision, environment, expected and actual result, and sanitized logs. Apply the predeclared scope from REQUIREMENTS §9. Distinguish failed, blocked, untested and out-of-scope from passed. Use an independent clean job for a private release and an independent reviewer for public promotion. Run negative cases on disposable copies with test keys, never real evidence, personal disks or release keys.

| Gate | Procedure and failure controls | When |
|---|---|---|
| G1 | Validate inventory and generated profiles. Build changed packages with mock and `rpmlint`. Exercise stock Fedora install/update/remove and compare host state. Check each OCI, live, category and `all` manifest independently. Removing an expected RPM must fail; an unrelated absent RPM must not. | Inventory and both OCI variants per change; full repository and live checks nightly and per candidate |
| G2 | Verify repository bootstrap on a clean client, apply a signed update, rotate and revoke test keys. Reject changed packages, metadata, images and untrusted signatures. Test extras consent, refusal, installation, removal and corrupted input. Run `shellcheck` and recipe checks. | Trust changes, nightly recipe drift and every candidate |
| G3 | Use disposable QEMU guests (x86_64: SeaBIOS + OVMF; aarch64: `edk2-aarch64` UEFI only, no BIOS), checking actual Secure Boot state on UEFI — on aarch64 that needs the QEMU backend, as Apple Virtualization has none. Verify desktop readiness, identity and posture. Install with and without LUKS, detach ISO, reboot, update, reboot again and exercise each supported upgrade. Interrupt transactions and fill storage on separate clones. Recover via rescue media or a retained kernel, verify unlock, user-file hashes and posture. | Nightly/on demand and every candidate |
| G4 | Disconnect networking. Observe block writes externally from discovery through shutdown on disposable disks, including hot-plug, existing swap and an unclean filesystem. Any write fails even if hashes match. Export a known report to separate encrypted storage, verify after reboot, test full volume, migration and ephemeral isolation. | Boot/storage changes and every candidate |
| G5 | Reconstruct the package set, verify provenance and digests, review advisory status and attach results for declared hardware and VMs. Reject unapproved drift, missing mandatory evidence and post-test changes. Add public support and release review only on the publication path. | Before every promotion |

**Functional checks [N13].** Resolve `test_id` only to reviewed procedures in `tests/checks/`. Presence and version probes are diagnostics, not qualification. Run representative local inputs as an ordinary user under enforcing SELinux and assert output. For hardware-only behavior record the procedure and measured result. Include an offline, keyboard-only exercise: discover help, annotate a sample, export a readable report and retrieve it after reboot.

**Posture [S1–S4, S7, S14, S17].** At live boot and each installed transition verify enforcing state, least privilege, account boundaries, service and socket activation, IPv4/IPv6 TCP and UDP exposure, actual filtering on an isolated test network, and outbound traffic against the documented baseline. Record necessary client sockets separately. A running firewall or a TCP-only listing is insufficient.

**Hardware and budgets [N10–N12].** Start with the owner's hardware and VMs. Record model, firmware, media, release, date, workload, sample count, idle interval, thresholds and results separately. Measure boot-selection-to-interactive time, settled desktop RAM and memory workflows against REQUIREMENTS §10. Record real USB and relevant adapter checks. Before broader claims, qualify physical Intel and AMD systems, Secure Boot, graphics, HiDPI, docks, external displays, storage, wired/wireless connections, audio and suspend/resume. Publish failures and untested devices alongside supported hardware only if going public.

### 9.1 SELinux compatibility [S1, S15, S17]

Keep the Fedora enforcing policy as the baseline. A successful version probe or container run cannot establish installed-system compatibility. Exercise the intended user, desktop launch, service context, storage and output paths on booted guests. Pay particular attention to nonstandard install locations, mounted volumes and files restored during an upgrade.

Collect the test interval, policy version, enforcing state, process and file contexts and relevant access vector cache (AVC) denials from the guest audit log. Redact personal paths and identifiers. Correlate the operation with the denial; distinguish ordinary file permissions, missing privileges and service or container sandbox restrictions. An unrelated denial is not a diagnosis, and an empty audit log is not proof of success.

Prefer upstream layout, correct persistent file labels and packaging fixes. Never generate and apply allow rules automatically. A necessary targeted policy change requires an owner-reviewed rationale, the smallest permission change, a passing workflow test and a negative test proving unrelated private data is still inaccessible. Re-run after reinstall, reboot and upgrade. A required workflow that still fails under enforcement blocks that profile.

## 10. Release process

1. **Freeze.** Pin the source snapshot, release revision, profiles, target, builder and base digests, source checksums, build configuration, package identities and repository snapshots. Retain retrievable inputs, not just URLs. Resolve all mandatory coverage and support gaps for the declared scope.
2. **Build and sign packages.** Use disposable workers with no key access. A separate signer may handle private candidates under owner-approved policy. Public signing needs explicit human authorization and separate credentials. Sign final RPMs first, regenerate repository metadata from those bytes, then sign metadata. Preserve the signed snapshot unchanged. Rehearse with isolated test keys [S5, S10, S12].
3. **Compose and attest.** Build ISO and OCI from the frozen verified snapshot. Generate SHA256 sums and detached signatures, sign OCI digests, and bind an SPDX or CycloneDX SBOM and signed provenance to each ISO, repository snapshot and OCI digest. Independently verify bootstrap fingerprints and require both DNF signature checks [S8, S11].
4. **Qualify.** Stage signed content locally. Exercise G1–G5 on the exact candidate using the intended client configurations. Verify the complete manifest and independently reconstruct the package set. Compare byte identity separately; do not call an artifact reproducible without proof [N7, N15].
5. **Promote locally.** Select only a verified immutable snapshot as described in §2.1. Retain the last working snapshot and recovery instructions. A content change always produces a new candidate. Nothing is uploaded.

### 10.1 Maintenance

For an installed private client, attach the approved snapshot read-only at the documented local repository path. Verify the release identity, package and metadata signatures and perform the update transaction with only the local project source temporarily enabled alongside trusted Fedora sources. Rehearse on a clone first. Missing media must fail the requested project update without blocking routine Fedora updates. Reboot and recheck posture, workflows and data. A retained repository is not a system backup; preserve separate recovery media and user backups [F27, F35].

Schedule local advisory and upstream version comparisons against the SBOM. Report affected versions, viable fixes and mitigations to the owner. Exercise supported Fedora transitions on disposable copies before recommending them. Rehearse rotation and revocation with test keys, including rejection of revoked signers and recovery for existing clients. Optional bundles for fully disconnected updates must include required dependencies and reject incompatible or changed inputs [F28, F30, S12, S13].

### 10.2 Optional public distribution

Only after a separate decision, establish public testing and stable channels, publish trust information, advisories, support windows and migration guidance, and obtain human legal and release sign-off [F16, N6]. Compose a new candidate if public metadata or trust configuration differs from the private image. Test the public configuration, then promote those exact signed bytes from testing to stable without rebuilding. The local scheduler has neither a publication action nor public credentials.

## 11. Known risks

| Risk | Mitigation |
|---|---|
| Large dependency trees or unavailable providers | Time-box feasibility. Escalate mandatory gaps; do not silently drop them or treat an inventory row as a passing check. |
| SELinux or privilege regressions | Functional tests as the intended user plus installed-system posture checks at each transition. |
| Fedora trademark misuse | `generic-release` from day one; guideline review is a release gate |
| kiwi profile drift between Fedora releases | Keep our delta to upstream description minimal and rebased, not forked |
| Wireless injection gaps on stock kernel | Document supported chipsets; akmods deferred [F13] |
| Stale or unavailable update path | Block publication without a verified update channel and support owner; retain the previous snapshot and rehearse recovery. |
| Vendor URLs/checksums in `crosscut-extras` recipes drift | Nightly `check.sh`; prefer `repo` method where a vendor repo exists |
| Full local rebuild gets slow as gap packages grow | Cache verified inputs for development; keep independent clean reconstruction for release evidence. |
