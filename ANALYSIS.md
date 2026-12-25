# crosscut distribution review

**Status: proposed for review, not approved for implementation.** 2026-12-22.

**Recommendation:** Keep the Fedora-native architecture. Before expanding the package catalog, prove that someone other than the builder can install a small system, receive a signed update, recover from a failed update and keep their work. Make that demonstration the first integration milestone.

This is a design review of [REQUIREMENTS.md](REQUIREMENTS.md), [SPEC.md](SPEC.md) and [WORKPLAN.md](WORKPLAN.md). Those documents remain authoritative. Licensing was not used to rank technical merit; this analysis does not waive the project's publication rules. No build, hardware test, package availability check or upstream feasibility study is claimed here.

## How to review

- **Maintainers:** Start with [decisions](#decisions-for-maintainers). Decide which promises the project can maintain, not just which features it can build once.
- **Review agents:** Check the [findings](#findings) against the cited sections, then challenge the proposed [release gates](#release-gates). Report contrary evidence, missing failure cases and the smallest correction. Review does not authorize edits, builds, signing or publication.
- **Both:** Refer to decisions by `D` number and findings by `A` number. Use the [review format](#review-format). All decisions below are open. The new requirement IDs are proposals, not assignments.

## Product direction

The existing goal is familiar workflows on an RPM, SELinux and DNF base. Keep that compatibility target. Judge the distribution by whether a professional can trust it on unfamiliar hardware, without connectivity, and after months of updates.

Keep the stock signed Fedora boot chain, SELinux enforcing, Xfce, Anaconda, RPM-owned configuration, a single inventory and a local build path. Reuse upstream work. A custom kernel, installer, desktop or package manager would create maintenance obligations without addressing the largest gaps.

Three user journeys distinguish a distribution from a collection of packages:

1. **Existing Fedora user:** Add a trusted repository, install a supported set, update it and remove it without replacing the host's identity, desktop or security policy.
2. **Field analyst:** Boot offline, identify evidence and working storage, examine a known sample, export a report to encrypted working storage and verify it after reboot. The evidence device receives no writes.
3. **Installed workstation user:** Install with encryption, apply updates, recover from an interrupted transaction and upgrade to the next supported Fedora release without losing work.

## Decisions for maintainers

| ID | Decision | Recommended position | Cost or alternative |
|---|---|---|---|
| D1 | What separates a private build from a public release? | Require signed updates, verified downloads, a support window and a named incident owner before public beta. Keep local builds independent of hosting. | Hosting and incident response become ongoing responsibilities. Without them, keep releases private. |
| D2 | What does installing on stock Fedora promise? | Promise the same supported software, not automatic conversion to the distribution. Keep branding and system policy opt-in. | Two installation paths need tests; existing Fedora users retain control. |
| D3 | What earns a place in the default image? | Select by supported offline workflows, maintainership and size. Treat upstream inventories as coverage references. | A catalog entry need not imply installation or support. Changes to existing mandatory inclusions require explicit approval. |
| D4 | What forensic claim can the project make? | Require a distinct, tested evidence-safe boot mode for v1. Separate it from normal live and persistent sessions. | If zero-write behavior cannot be demonstrated, withdraw the evidence-safe claim rather than infer it from installed tools. |
| D5 | Which system delivery model should ship? | Keep traditional Fedora as the baseline. Compare recovery and upgrade behavior with Atomic/bootc before committing to a second model. | A second edition doubles several test paths. Adopt it only if the recovery benefit justifies that cost. |
| D6 | What is the portable workstation promise? | Make encrypted persistence and local documentation mandatory for stable v1. Preserve an explicitly ephemeral boot option. | Storage exhaustion, migration and recovery become release tests. A documented overlay alone is cheaper but weaker. |

## Findings

The references below identify the current design. Consequences are risks inferred from that design, not observed runtime failures. **Before expansion** means resolve the contract before parallel packaging; **before publication** means require evidence on the candidate that will ship.

### Before expansion

| ID | Source | Gap and recommended correction |
|---|---|---|
| A01 | F4, F21; SPEC §§5, 8–9; TG.1, TF.4 | The smoke test expects every packaged row on images that deliberately contain subsets. Generate the expected list per profile. Test the shipped `top` OCI image as well as the CI `default` image, the live ISO and category sets. Removing an expected package must fail; omitting an unrelated package must not. |
| A02 | F5; SPEC §§1, 7; TE.1, TC.2 | Tool metapackages alone cannot reproduce branding, menu and policy. Separate repository access from `crosscut-release`. Verify the complete `default` transaction on stock Fedora and compare identity, enabled services and firewall policy before and after. |
| A03 | F9, F16; SPEC §§3, 8 | The local repository is a build-time mount. It does not provide a runtime source for larger sets. Define a documented local mount for development and a signed repository for published images. Test a fresh container without the builder's filesystem. |
| A04 | F15; SPEC §§3, 7.1; TF.3 | The extras package is described as present by default but absent from the explicit image list. Generate image contents and menu expectations from the same profile. Check that each visible launcher has an installed target. |
| A05 | F6, F17–F19, F21–F23; SPEC §4; TB.1–TB.4, TD.n | The inventory check names only part of the mandatory scope. Raw row totals cannot prove coverage after deduplication. Record source revision and mapping for each decision, distinguish planned from verified packages, and report unmet mandatory requirements separately from justified skips. |
| A06 | S6; SPEC §6 | The source-only rule and proposed vendor binary or prebuilt image exceptions disagree. Choose a consistent provenance policy. Record origin, verification, update owner and review date for each approved exception. A signature alone does not establish a source build. |
| A07 | N1, N3; SPEC §§3, 5; T0.2–T0.5 | The plan chooses `RELEASEVER` after release-specific work. Moving repositories and date-based versions also change inputs. Pin the target before the first build and derive release versions from recorded inputs, not the rebuild date. |
| A08 | N4; SPEC §2; T0.1, TF.3 | The 5 GB target becomes a hard gate, and `make help` is required but absent from the interface. Specify the hard media limit in bytes, account for persistence space separately, and make the documented target list match the workplan. |
| A09 | WORKPLAN rules 1–3, P1–P3 | Directory ownership does not resolve concurrent inventory, spec and Makefile changes. Assign one integrator for shared contracts. Freeze a reviewed schema before generation and distinguish early partial integration from qualification of the complete repository. |

### Before publication

| ID | Source | Gap and recommended correction |
|---|---|---|
| A10 | F16, S8, N5; SPEC §10; TH.3, Later | Publication precedes scheduled update hosting. Move update readiness into the publication gate. Prove a clean installed client can receive a project fix without reinstalling or adding an undocumented repository. |
| A11 | S5; SPEC §§6, 10; TH.3 | `make repo` generates metadata before final RPM signing, which can change the bytes it describes. Freeze the candidate revision, sign RPMs, regenerate metadata, sign metadata, then compose and test the images. Promote the exact tested artifacts; do not rebuild after approval. |
| A12 | N1; SPEC §§2–3, 10 | A clean checkout is not a historical build record. Retain source checksums, builder digest, repository snapshots or retrievable immutable inputs, package versions and hashes, configuration and final artifact digests. Prove an independent rebuild can recover the same package set. |
| A13 | S1–S4, S7, S9; acceptance 2; TG.5 | The TCP-only check misses UDP, and an active firewall does not prove inbound policy. Test both IP families, documented client exceptions, socket activation, live credentials, actual filtering and unexpected outbound traffic on live, installed and updated systems. Extend independent review beyond S1–S6. |
| A14 | F1–F2; SPEC §9; TF.3, TG.4 | Live boot and a manual install do not exercise the installed lifecycle. Automate encrypted and unencrypted installs, first boot, update, reboot and recovery. Verify Secure Boot is actually enabled on the UEFI path. Test BIOS separately. |
| A15 | Goal, F10, F21; SPEC §§3, 9 | Forensic software and a persistent overlay do not establish evidence safety. Define distinct storage behavior for each boot mode. Measure writes from initial device discovery through shutdown, including hot-plug and error paths. |
| A16 | F8; acceptance 3; SPEC §§7, 9 | A version string or valid launcher does not prove a useful workflow. Exercise representative local fixtures as an ordinary user under enforcing SELinux, with connectivity disabled. Assert the output, not just the exit code. |

## Proposed requirement changes

Promote **F16 and S8** for public distribution and **F10** for stable v1, subject to D1 and D6. Retain N5: building locally must not require publication credentials. The following IDs continue the existing numbering. **Must** means proposed for stable v1; **Should** means desirable but not a release condition unless adopted.

| Proposed ID | Priority | User-visible obligation or evidence |
|---|---|---|
| F24 | Must | Dedicated forensic live mode passes the evidence-device tests below. |
| F25 | Must | Persistent USB data is encrypted and recoverable; ephemeral boot does not silently reuse it. |
| F26 | Must | Searchable application catalog and essential documentation work offline. |
| F27 | Must | A documented recovery environment restores a bootable system without losing user files. |
| F28 | Must | Publish and test supported Fedora upgrade paths, including the first transition before recommending it. |
| F29 | Should | Accessible first-run guidance explains session mode, storage, updates and recovery without registration. |
| F30 | Should | Signed offline update bundles reject tampering and identify the intended release. |
| F31 | Should | Users can inspect and redact a diagnostic export before sharing it. |
| F32 | Should | Export and restore workstation configuration without exporting secrets by default. |
| F33 | Should | Recreate a case workspace from a manifest of versions, inputs and settings without embedding evidence. |
| F34 | Should | Provide tested VM appliances from the same release inputs as the ISO. |
| S10 | Must | Verify signed repository metadata as well as package signatures. |
| S11 | Must | Publish a software bill of materials and signed provenance for each ISO, repository snapshot and OCI image. |
| S12 | Must | Rehearse signing-key rotation and revocation with isolated test keys. Keep production keys out of build jobs. |
| S13 | Must | Monitor advisories and document triage, remediation, affected versions and retirement decisions. |
| S14 | Must | Document default outbound connections and verify no unlisted traffic in a controlled network. |
| S15 | Must | Define isolation boundaries for untrusted analysis inputs. Verify access to unrelated user data is denied where isolation is promised. |
| S16 | Must | Record evidence identifiers, integrity checks, UTC timestamps and handling history separately from source media. |
| S17 | Must | Recheck security defaults after installation, update, recovery and major upgrade. |
| N6 | Must | Publish support windows, end-of-life dates, incident contacts and migration guidance. |
| N7 | Must | Reconstruct a past release from retained inputs. Report byte-level differences separately. |
| N8 | Must | Automate install, update, upgrade and recovery tests for supported paths. |
| N9 | Must | Assign a support tier and accountable maintainer to every supported package. |
| N10 | Must | Publish a hardware matrix with model, firmware, release, date, result and known limitations. |
| N11 | Must | Set performance budgets against named reference systems and report regressions. |
| N12 | Must | Verify keyboard navigation, visible focus, contrast, scaling and accessible installation and recovery guidance. |
| N13 | Must | Every core application passes a functional test against known input or an explicitly documented hardware check. |
| N14 | Should | Verify localized installation, keyboard layouts, fonts and essential documentation for supported languages. |
| N15 | Should | Compare independent build outputs byte for byte and explain remaining differences. |

## Product and maintenance standards

### One catalog, different support commitments

Do not overload `status` in `tools.tsv`. It describes how software is obtained, not how well it works or who fixes it. Keep image membership, delivery method, verification state and support level independent.

| Tier | Meaning |
|---|---|
| Core | Named owner, release-blocking functional checks and security response. |
| Supported | Named owner, maintained updates and tested installation plus relevant functional checks. |
| Community | Available with an explicit limit on support. Not part of a promised core workflow. |
| Experimental | Explicit opt-in, outside stable defaults. |
| Retired | Removal reason, last supported release and migration guidance recorded. |

Record a stable ID, summary, upstream and source references, owner, tier, supported architectures, offline behavior, required privileges and reviewed test identifier. Keep generated versions and hashes in release manifests. Do not execute arbitrary shell text from inventory rows in privileged jobs.

Generate the menu and offline catalog from this information. Show what is installed, what works disconnected, where local help lives and when elevation is necessary. For a useful desktop test, have a first-time user locate a sample, annotate a finding, export a readable report and retrieve it after reboot using only local help. Test the same path using keyboard navigation and display scaling.

### Reference targets for discussion

These are **unmeasured proposals**, not current results or approved service commitments. Before adoption, name the hardware, media, firmware, workload, timing boundaries and measurement procedure. Separate VM and physical results. Publish failures as well as passes.

| Measure | Proposed target |
|---|---|
| Default ISO | At most 5 GB target; separately demonstrate fit on the intended 8 GB medium. |
| Idle Xfce desktop | At most 1.5 GB RAM on the reference install after startup settles. |
| Live boot | At most 45 seconds from boot selection to an interactive desktop on reference media. |
| Memory profiles | Qualify basic use at 4 GB and the recommended workflow at 8 GB. |
| Core checks | 100% pass; skipped and untested are not passes. |
| Default network posture | Zero unexpected inbound services or undocumented automatic outbound connections. |
| Critical advisories | Triage within 24 hours of notification; publish a tested fix within 72 hours of a viable fix becoming available, or issue an explicit mitigation and status update. |

Start hardware qualification with documented Intel and AMD systems and representative VMs. Cover Secure Boot, graphics, HiDPI, external displays, docks, storage, wired and wireless connectivity, audio and suspend/resume. Distinguish **passed**, **failed** and **not tested**. Do not generalize from a single adapter or VM.

## Release gates

Use disposable systems, benign fixtures and test keys for rehearsals. A passing container test does not substitute for a desktop, installed-system or hardware result.

| Gate | Required demonstration | Evidence that should stop promotion |
|---|---|---|
| G1 — Small system | Build locally; install the default software set on stock Fedora; boot the ISO; run the shipped OCI profile. Verify both presence and intentional absence against each manifest. | Unexpected host rebranding or policy change, missing core package, broken runtime repository or a profile test that passes after removing a required package. |
| G2 — Trust and updates | Bootstrap trust on a clean client, apply a signed project update, rotate a test key and exercise rejection of altered RPMs, metadata and downloads. Verify the published OCI digest and ISO signature. | Any altered or untrusted artifact accepted, stale metadata describing different package bytes, or an update requiring the builder's filesystem. |
| G3 — Installation and recovery | Install to blank disks with and without LUKS. Reboot without live media. Exercise interrupted updates, full storage and a previous working kernel. Compare user-file hashes after recovery. | Data loss, lost encryption access, unusable recovery instructions, weakened security defaults or failure to boot the installed system. |
| G4 — Field use | Boot disconnected. Observe instrumented disposable evidence disks from discovery through shutdown, including existing swap, an unclean filesystem and a hot-plugged device. Export a report elsewhere. Separately test encrypted persistence, a full overlay and ephemeral boot. | Any evidence write, automatic swap use on evidence, accidental persistence, an unreadable saved report or essential help requiring a network. |
| G5 — Candidate | Independently verify the frozen candidate on reference hardware, review known issues, reproduce the package manifest and confirm support coverage. Publish only approved digests. | Unexplained input drift, untested mandatory paths, missing support owner or any change to artifacts after qualification. |

For G4, observe block writes as well as comparing hashes: a restored byte sequence does not prove there were no writes. Disable automatic mounting, repair, journal replay, indexing and network activation in forensic mode. Publish limitations and when a hardware write blocker is required. A software mode alone is not a universal evidence-preservation guarantee.

## Workplan changes

Keep workstreams A–H. The following sequence is a proposed change to the existing phases, not a second task tracker. Put each accepted change into the existing workplan with an owner, dependencies, a negative test and the artifact required for review.

| Stage | Change to the current plan | Exit condition |
|---|---|---|
| Foundation | Move T0.5 ahead of T0.2. Resolve D1–D6, validate the branded boot path, define release inputs and compare recovery options before expanding the catalog. | Target, delivery model, image profiles, signing boundary and owner for every shared file are recorded. |
| First integration | Bring a small real package set, config RPMs, test repository, live image, OCI image and installed-system checks together before broad P2 fan-out. Start user documentation here. | G1–G3 demonstrated locally with test keys and a second reviewer. |
| Workstation | Qualify desktop, persistence, forensic mode, accessibility, offline help and representative hardware. | G4 passes; documented support claims match the hardware results. |
| Catalog expansion | Expand only against the agreed inventory schema, support tiers and measured image budget. Test each profile and the complete supported repository. | Required coverage reconciles to sources; no unsupported entry is counted as a working core capability. |
| Public beta | Move F16 ahead of TH.3. Rehearse signing, client update, rollback, incident handling and independent installation from user instructions. | Public update path works, support dates are published and G1–G5 pass for the beta's advertised scope. |
| Stable and maintenance | Retain human signing and publication approval. Requalify the final candidate, monitor updates, test Fedora transitions and retire unsupported releases explicitly. | Stable promises have evidence and owners. Repeat affected gates on every subsequent release. |

Assign ongoing responsibility for release engineering, desktop experience, platform security, hardware, lifecycle, forensic integrity and documentation. These are responsibilities, not seven mandatory new teams. Keep independent verification separate from authorship and production signing under human control.

## Review format

Use one response per disputed decision or finding. A reviewer may agree with a risk and reject the proposed remedy.

| Field | What to report |
|---|---|
| Reference | Decision or finding ID, source file and requirement, section or task. |
| Position | Accept, amend, reject or defer. For deferral, identify the affected claim and when to reconsider. |
| Evidence | Exact source conflict, counterexample or artifact result. Label inference and untested assumptions explicitly. |
| Recommendation | Smallest change, alternative considered, user impact and ongoing maintenance cost. |
| Verification | Expected outcome, a failure case that must be caught, and the evidence an independent reviewer can inspect. |
| Ownership | Proposed responsible workstream and any decision reserved for a maintainer. |

Record accepted user promises in `REQUIREMENTS.md`, the mechanism in `SPEC.md`, and the owner and verification in `WORKPLAN.md`. Do not mark a proposal implemented because it was approved, or a release ready because its design was reviewed.
