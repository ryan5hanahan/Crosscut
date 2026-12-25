# Requirements

Codename: **crosscut** (set 2026-12-22; `NAME` in the Makefile. Still changeable before first public release).

This is the product contract. [SPEC.md](SPEC.md) defines mechanisms and [WORKPLAN.md](WORKPLAN.md) assigns verification. [ANALYSIS.md](ANALYSIS.md) records the original review; its proposals are incorporated here, not evidence that any gate has passed.

**Private first.** The initial product is one owner's distribution, built, tested, updated and retained locally. A private release is a complete outcome, not a beta awaiting publication. No hosted CI, remote Git service, registry, public repository, second operator or public support obligation is required. Public distribution is a separate, explicit future decision.

## 1. Goal

A Fedora-based live and installable security workstation for security research, penetration testing, digital forensics and incident response. Preserve familiar workflows on RPM, SELinux and DNF. Success means a user can work disconnected, protect evidence, receive trusted updates and recover without losing work. Package count alone is not a measure of support.

"Re-implementation of Kali" means **equivalent function**, not a copy: no Kali names, artwork, or packages are reused.

## 2. Prior art (read before building)

- **Fedora Security Lab** — the existing official Fedora security spin (Xfce, small tool set). We start from its package list and go further on tool coverage, metapackages and gap packaging. Anything it already solves, we reuse.
- **Kali** — reference for tool selection, metapackage layout, menu taxonomy and defaults.

## 3. Users

| User | Needs |
|---|---|
| Owner and operator | Select a personal profile, schedule repeatable builds and tests, inspect a short exception report and keep the last working system available |
| Field security practitioner | Boot on unfamiliar hardware, work offline, choose ephemeral or encrypted persistent storage, no exposed services by default |
| Forensic analyst | Identify evidence and working storage, examine a sample without writing to its source, export and verify a report |
| Fedora/RHEL admin using Fedora | Install, update and remove supported software on existing Fedora without replacing its identity, desktop or security policy |
| Installed workstation user | Install with encryption, recover an interrupted update and follow a tested Fedora upgrade path |
| Student / CTF player | VM-friendly ISO, container image, discoverable tool menu |

## 4. Functional requirements

**M** = mandatory for the full stable v1 contract, **S** = should ship when qualified, **L** = later, **P** = only if distributing publicly. The initial private profile declares its selections before building and must meet the applicable gates in §9. Record gaps against full v1 separately; selecting a smaller private profile does not redefine full v1. Neither a catalog entry nor a successful build establishes support.

| ID | Pri | Requirement |
|---|---|---|
| F1 | M | Bootable hybrid live ISO for the x86_64 release target, UEFI + BIOS, Secure Boot working (stock signed Fedora shim/kernel). aarch64 deliverables are in F12. |
| F2 | M | Installable to disk from the live session (Anaconda), with LUKS full-disk encryption offered |
| F3 | M | Xfce desktop (same choice as Kali and Security Lab; light, works in VMs) |
| F4 | M | `crosscut-tools-<category>`, `-top` (~10–15 essentials), `-default` (ISO software set including `top`) and `-all` (all stable categories). Select defaults by supported offline workflows, upkeep and size; respect mandatory inclusions and exclusions. |
| F5 | M | On stock Fedora, adding the project repo and installing, updating or removing `crosscut-tools-default` must not rebrand the host, replace its desktop or impose system policy. Use a local repository in development and F16 for public builds. |
| F6 | M | Map every Kali default entry and each additional inventory obligation to a stable `tools.tsv` ID and pinned source reference. Distinguish delivery, profile, support and verification. Name equivalents and justify skips. A skip or optional download cannot satisfy a mandatory inclusion. |
| F7 | M | Tools missing from Fedora packaged as RPMs in the project repo, built locally from upstream source with mock |
| F8 | M | Application menu grouped by category matching the metapackages |
| F9 | M | Produce a signed, versioned `crosscut-tools-top` OCI image in local storage. A fresh container can add larger sets through a documented local mount without builder state. Only a future public release needs a registry, public channel and `latest` pointing to the stable digest. |
| F10 | M | Offer clearly distinct ephemeral and encrypted persistent USB sessions. Show mode, available space, exhaustion and recovery guidance. A normal ephemeral session must not reuse persistent data. |
| F11 | S | Bundled wordlists package (rockyou-class lists where licence allows redistribution) |
| F12 | M | aarch64 target for Apple Silicon (owner's local workstation + UTM/QEMU VM), built natively on an aarch64 host. Primary deliverable: a qcow2/raw disk appliance (F34); also an aarch64 live ISO for install/recovery, from the same arch-parametric kiwi `Xfce-Live`/`Xfce-Disk` profiles. UEFI-only (no BIOS); Secure Boot uses the signed `shim-signed-aa64`/`edk2-aarch64` chain and needs UTM's QEMU backend (Apple Virtualization offers no Secure Boot/TPM). Cloud and WSL images remain later (L). |
| F13 | L | Out-of-tree wireless drivers via akmods (injection-capable chipsets not covered by mainline) |
| F14 | L | Additional Atomic/bootc edition only after an early comparison of upgrade, recovery and maintenance costs. Traditional mutable Fedora is the v1 baseline. |
| F15 | M | `crosscut-extras`: a post-install script the user runs to install tools we cannot redistribute for licence reasons. It shows the vendor's licence/terms link, requires explicit acceptance, then fetches from the vendor and installs. Never runs automatically |
| F16 | P | Before public beta, provide signed testing and stable repository channels, independent trust bootstrap, a tested client update path and support contacts. Promote tested content without rebuilding. Private updates use signed local snapshots instead. |
| F17 | M | Full ProjectDiscovery suite: nuclei (+ an offline nuclei-templates snapshot), subfinder, httpx, naabu, katana, dnsx, tlsx, uncover, interactsh, cdncheck, asnmap, mapcidr, alterx, shuffledns, chaos-client, notify, proxify, cvemap. Core ones (nuclei, subfinder, httpx, naabu, katana, dnsx) in the default set |
| F18 | M | Tool inventory also covers what Parrot ships beyond Kali: cloud tooling (awscli, azure-cli, rclone, s3backer), NFC/RFID (libnfc, mfoc, mfcuk, mfterm, libfreefare), automotive/CAN (can-utils, scantool), and extras such as etherape, pev, python3-shodan, rtlsdr-scanner. Each gets a `tools.tsv` row and the usual ship/replace/skip decision |
| F19 | S | Privacy set, modelled on Parrot's: tor, torsocks, torbrowser-launcher, onionshare, mat2, nyx, plus encrypted-storage tools (gocryptfs, cryfs, zulucrypt or equivalent) |
| F20 | L | System-wide Tor routing mode (AnonSurf equivalent). Deferred: transparent redirection that leaks is worse than none, so it needs its own design and leak tests |
| F21 | M | Tool inventory also covers the SANS-associated distros, for what Kali and Parrot lack: **Slingshot** (pentest, including the C2 frameworks from its C2 Matrix edition), **SIFT Workstation** (DFIR/forensics) and **REMnux** (malware analysis). Every tool gets a `tools.tsv` row and a decision; these additions go in their category and `-all`, not in the default ISO set, unless promoted individually |
| F22 | M | Explicitly requested tools, shipped regardless of whether a source list contains them (add to this list as they come up): **chisel** (jpillora/chisel, TCP/UDP tunnel over HTTP; MIT, Go) — in `post-exploit` and the default set. Check for a package-name clash with unrelated projects also called "chisel" before naming the RPM |
| F23 | M | Inventory must cover these domains explicitly — the agent cites a source list per tool and may not skip a whole domain: **C2 frameworks** (from the source distros and the C2 Matrix), **AD/identity attacks** (Kerberos/SMB tooling, BloodHound + SharpHound and its neo4j dependency, Impacket scripts), **phishing/social engineering**, **cloud attack tooling** (AWS/Azure/GCP and Kubernetes assessment, beyond the cloud CLIs in F18), **container/supply-chain scanning** (image and IaC scanners), **OSINT/recon**, and **reporting/collaboration**. C2, phishing and any server component ship installed-but-disabled, opt-in, and outside the default ISO set [S2]; license-blocked ones become `fetch` entries |
| F24 | M | Provide a distinct forensic live mode: no automatic networking, persistence, mounting, swap activation, repair, journal replay or indexing of evidence. Demonstrate zero writes to evidence devices from discovery to shutdown and publish limitations. |
| F25 | M | Protect persistent USB contents at rest. Support explicit unlock, safe recovery when full, preservation across supported upgrades and warned, intentional removal. |
| F26 | M | Provide a searchable offline application catalog and local help for installation, session modes, recovery and core workflows. Show installation state, offline capability, required privileges and support tier. |
| F27 | M | Document and test a recovery path to a bootable system after a failed update, including encrypted storage and a previous working kernel, without loss of user files. |
| F28 | M | Publish supported Fedora upgrade paths. Qualify each transition, including the first, before recommending it; document unsupported paths and recovery. |
| F29 | S | Accessible, local first-run guidance explains session, storage, updates and recovery without registration, automatic installs or telemetry. |
| F30 | S | Signed offline update bundles identify the intended release and reject tampered or incompatible inputs. |
| F31 | S | Users can preview and redact diagnostics before explicitly sharing them. |
| F32 | S | Export and restore workstation settings without including secrets by default. |
| F33 | S | Recreate a case workspace from versions, input identifiers and settings without embedding evidence in the manifest. |
| F34 | M | aarch64 disk appliance (qcow2/raw) is the owner's daily-use VM, composed from the same release inputs as the ISO; boots in UTM (QEMU backend for Secure Boot) and `qemu-system-aarch64` with HVF. Other VM appliances (e.g. x86_64) remain S. |
| F35 | M | Update an installed private system from a verified local repository snapshot without reinstalling, registering a public service or leaving a broken repository enabled when media is absent. Keep the last known-good snapshot and recovery instructions. |

## 5. Security & default-posture requirements

| ID | Pri | Requirement |
|---|---|---|
| S1 | M | Keep SELinux enforcing on live, installed, updated and recovered systems. Test actual workflows and correlate failures with audit evidence. Prefer correct packaging and labels; no automatic policy grants, global permissive mode or silent exemptions. Owner review is required for any narrow policy change. |
| S2 | M | No unexpected non-loopback TCP or UDP services over IPv4 or IPv6, including socket-activated services. Disable servers by default. Document necessary client sockets separately; a firewall is not an excuse for a listening service. |
| S3 | M | firewalld on, default-deny inbound |
| S4 | M | Non-root default user with sudo; live session user has no remote-login path. No fixed credentials on installed systems (set in Anaconda) |
| S5 | M | Fedora repos always use `gpgcheck=1`. Unsigned project content is for private development only. Released RPMs must be signed and verified for image composition and client installation. No `curl | sh`. |
| S6 | M | Project packages are built from pinned upstream sources with verified checksums, including bundled dependencies. No prebuilt binary or opaque image substitutions. Stock Fedora inputs and user-selected external downloads have distinct trust rules (S5, S9). |
| S7 | S | Privileged capture tools usable without full root where upstream supports it (e.g. wireshark group/capabilities) |
| S8 | M | Retain SHA256 sums, detached image signatures, signed OCI digests and independently verifiable key information alongside private releases. Publish these only if distributing the artifacts. |
| S9 | M | `crosscut-extras` verifies every download using a pinned vendor key fingerprint or SHA256 over HTTPS and fails closed before execution or installation. |
| S10 | M | Sign final project repository metadata and require both metadata and package verification for private releases and public clients. |
| S11 | M | Generate a software bill of materials (SBOM) and signed provenance bound to each released repository snapshot, ISO and OCI digest. Retain locally; publish alongside any public artifact. |
| S12 | M | Keep signing keys out of ordinary jobs and agents. Rehearse rotation and revocation with test keys. The owner may pre-authorize a restricted local signer for private candidates, never public signing or publication. |
| S13 | M | Automate advisory checks against retained manifests. Report affected versions, fixes, mitigations and retirement decisions privately to the owner. Public distribution additionally requires an incident contact and published advisories. |
| S14 | M | Document automatic outbound connections and show no unlisted traffic on a controlled network. Forensic mode has no automatic network activation. |
| S15 | M | State the isolation boundary for untrusted inputs. Verify denial of access to unrelated user data wherever isolation is advertised. |
| S16 | M | Record evidence identifiers, integrity checks, UTC timestamps and handling history separately from source media. Document hardware write-blocker guidance. |
| S17 | M | Verify security posture after installation, update, recovery and major upgrade, not just on the live ISO. |

## 6. Legal / branding requirements

| ID | Pri | Requirement |
|---|---|---|
| L1 | M | Comply with Fedora trademark guidelines: ship `generic-release`/`generic-logos` (not `fedora-release`/`fedora-logos`); describe as a "Fedora Remix" only as those guidelines permit. **Verify current guideline text before first public release** |
| L2 | M | No Kali/OffSec trademarks, artwork or naming |
| L3 | M | Only redistributable software in the image and project repo. Tools whose licence blocks redistribution are not shipped; the user installs them post-install with `crosscut-extras` (F15), accepting the vendor's terms. Known cases: Burp Suite (one installer for Community/Pro; Pro needs the user's own licence, activated through its GUI on first launch — no headless activation), Nessus, Metasploit Pro, IDA Free. Ghidra is Apache-2.0 → packaged, not fetched. Chrome and the aws/azure/gcloud CLIs are redistribution-permitted → vendor-repo convenience (F18), not this path. |
| L4 | M | Every project package has a valid SPDX licence tag; anything Fedora Legal would reject is skipped and noted in `tools.tsv` |

## 7. Non-functional requirements

| ID | Pri | Requirement |
|---|---|---|
| N1 | M | Repeatable build: `make iso` from a clean checkout on the documented Fedora Linux build environment resolves all prerequisites. Historical reconstruction and byte identity are N7 and N15. |
| N2 | M | Run inventory and profile-specific OCI checks for each change. Local scheduled or on-demand runs build and boot the ISO and exercise installed-system paths. Use the same checks without any hosted runner. Bind results to the exact candidate. |
| N3 | M | Pin the current stable Fedora target before any build. Change `RELEASEVER` deliberately with refreshed inputs and qualification, not implicitly when upstream changes. |
| N4 | M | Target ISO ≤ 5,000,000,000 bytes. Hard limit: the complete bootable layout must fit both 8,000,000,000 bytes and the measured usable reference medium. Report persistence overhead and usable space separately. |
| N5 | M | Local packages, repository, ISO and OCI image build without project hosting, accounts or production secrets. Source acquisition can use upstream networks; offline use is a separate promise. |
| N6 | P | Before public beta publish contacts, support windows, end-of-life dates, security response policy and migration guidance for each supported release. |
| N7 | M | Reconstruct a previous release's exact package set from retained immutable inputs. Report unexplained drift as a failure and byte differences separately. |
| N8 | M | Automate installation, update, supported major upgrades and recovery, including interrupted transactions and full storage. |
| N9 | M | Assign each catalog entry a support tier. Every core or supported package has an accountable maintainer, qualification evidence and retirement policy. |
| N10 | M | Record hardware results locally with model, firmware, release, date, result and limitations. Distinguish passed, failed and untested. Publish only for publicly supported hardware. |
| N11 | M | Measure on the owner's reference systems and record budgets, method, results and regressions locally. Confirm public budgets before beta. |
| N12 | M | Test keyboard navigation, visible focus, contrast, display scaling and accessible installation and recovery guidance. |
| N13 | M | 100% of core applications pass functional checks against known inputs or a documented hardware procedure. Skips, missing results and version output alone do not pass. |
| N14 | S | Verify localized installation, keyboard layouts, fonts and essential help for advertised languages. |
| N15 | S | Compare independent outputs byte for byte and explain differences. Claim reproducibility only for artifacts proven identical. |
| N16 | M | One noninteractive local entry point prepares a private candidate from pinned inputs through gate reporting. Support scheduling, safe reruns, incremental development builds and clean qualification. On failure preserve previous artifacts, return nonzero and identify the blocked step. No implicit uploads, host upgrades, disk writes to physical targets or public release. |

## 8. Explicit non-goals (v1)

Custom kernel · mobile/NetHunter-style images · "undercover" theming · own mirror network · a custom installer · a custom tweaks/config GUI · forking any Fedora package we can use unmodified.

## 9. Acceptance and publication

**Private release (default).** Declare the personal package set, artifacts, enabled modes and target hardware before starting. Require G1–G5 for that scope, including signed local updates, recovery, enforcing SELinux and offline checks. G4 always checks disconnected use; its storage and evidence checks apply when those modes are selected. Unselected features are recorded as outside scope, not passed. Missing required evidence blocks promotion. The owner can use an independent automated check in a clean environment; no second person is required. Keep the results, manifests, images and update snapshots local.

**Full stable v1** requires every M and every selected option. **Public distribution (opt-in only)** additionally requires all P requirements, public trust and support arrangements and legal review before the first beta. Publish the declared scope and pass all gates for that scope; a public stable v1 must meet the full contract. Never claim forensic safety without the zero-write evidence. [SPEC.md §9](SPEC.md#9-testing) defines the procedures.

| Gate | Pass condition |
|---|---|
| G1 — Profiles | Build locally, exercise stock Fedora `default` without host conversion, boot the desktop, test the shipped OCI `top`, CI `default`, categories and `all` against their own manifests. Reject missing expected packages but tolerate absent unrelated ones. Validate inventory coverage, menu and offline help. |
| G2 — Trust | Bootstrap a clean client, apply a signed update, rehearse key rollover and reject altered RPMs, metadata, images and extras. Demonstrate an approved extra installs with consent and refuses without it. |
| G3 — Lifecycle | Boot BIOS and UEFI with Secure Boot verified on UEFI. Install with and without LUKS, reboot without media, update, recover and exercise supported upgrades. Preserve files, security posture and image identity; neither `fedora-release` nor `fedora-logos` is installed on distribution images. |
| G4 — Field use | Work disconnected under an ordinary account. Observe zero evidence writes including hot-plug and shutdown. Export a report to separate encrypted storage, recover it after reboot, test full persistence and prove ephemeral isolation. |
| G5 — Candidate | Independently verify frozen inputs, signed digests, applicable hardware and budgets, ownership and known limitations. Promote only the tested bytes to the local release store. Publication requires separate human approval. |

## 10. Decisions and calibration

The [review decisions](ANALYSIS.md#decisions-for-maintainers) are adopted as design constraints, not claims of implementation.

| Decision | Direction |
|---|---|
| D1 | Private builds need no hosting; a public release needs updates and accountable support. |
| D2 | Stock Fedora gets software parity, not automatic system conversion. |
| D3 | One catalog, explicit support tiers and tested profiles. Mandatory scope changes require maintainer approval. |
| D4 | Separate forensic mode with a measured zero-write claim and stated limits. |
| D5 | Traditional Fedora first; evaluate Atomic/bootc early, without committing to a second edition. |
| D6 | Stable v1 includes encrypted persistence and offline documentation alongside ephemeral boot. |

Start calibration on the owner's hardware at 1.5 GB idle desktop RAM, 45 seconds from boot selection to an interactive live desktop, 4 GB for basic use and 8 GB for the recommended workflow. For a future public service, target critical triage within 24 hours of notification and a tested fix within 72 hours of a viable fix becoming available, or issue mitigation and a status update. These are planning targets, not measured results or private service obligations. Record methods locally. A public name, host and support commitments are decisions for publication, not prerequisites for private use.
