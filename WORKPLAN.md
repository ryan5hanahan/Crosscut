# Private distribution workplan

Executes [SPEC.md](SPEC.md) against [REQUIREMENTS.md](REQUIREMENTS.md). The [analysis](ANALYSIS.md) explains review IDs D1–D6 and A01–A16. This is a plan, not a record of passing tests. Keep task IDs stable; dependencies and phase order, not numeric order, determine execution.

**Default path:** one owner, local automation and a signed personal release. P1 proves the first usable system; P2 qualifies the workstation. P3 scales the catalog when needed. P4 is the private release procedure, repeatable for the chosen profile without waiting for the full catalog. P6 maintains it. Skip P5 entirely unless the owner separately chooses public distribution.

> **Status (2026-12-25).** P0 and P1 are complete; P3 catalog/extras work is largely done, and an owner-directed **bug-bounty track over-delivers beyond the original v1 scope** (C2 launchers, recon/Android/web Tier-2 extras, offline playbooks + a redirectors doc, self-hosted **interactsh** plus **xsshunter / recon-vps / recon-fleet** Terraform modules, **bbrf**, and **uv** adoption). Both arches (aarch64 + x86_64) build and UEFI-verify a branded appliance carrying ~390 installed tools + **66** on-demand extras recipes.
>
> **Open for full stable v1:** P2 field modes — **F24** forensic zero-write, **F10/F25** ephemeral + encrypted-persistent USB; P2 baselines — **TG.8** size/boot/RAM and **N4** ISO size (◐ trimmed 6.06→5.4 GB; 5 GB target revised to "fits an 8 GB USB" — full web-pentest scope keeps 2 browsers + cloud SDKs + 385 tools); **SELinux enforcing**; P3 — **TB.4** per-tool test IDs, **TG.4** reconciliation, and the ~450 unbuilt `pkg` long-tail; and all of **P4** release engineering (signing, SBOM, signed-snapshot update G2/G5). The per-task ✅/◐ markers below are current; unmarked tasks are not yet done. Running detail lives in [docs/STATUS.md](docs/STATUS.md).

## Rules for every agent

1. Read the requirements and spec first. Raise a conflict with the owner. The owner approves changes to promises, support tiers, budgets or mandatory scope. Keep affected contracts aligned.
2. A integrates changes to shared build files, profiles and planning documents. B alone merges inventory changes. Submit proposed rows, source mappings, test identifiers and evidence to B; do not edit shared files concurrently [A09].
3. Record the target, source revision, expected result, failure control, actual result and artifact location for each task. A planned package is not verified. A missing, skipped or untested mandatory result blocks promotion.
4. Use isolated worktrees or separate run directories for parallel tasks. Record the source snapshot. No remote repository, PR service or hosted CI is required.
5. **Verify against the real target**, not memory: package existence via `dnf repoquery` in the builder container; build claims via an actual build. Report failures as failures.
6. Use disposable guests, synthetic data and test keys. Only the isolated signer can use a private signing key under owner policy. Jobs cannot grant themselves trust, modify the owner's running OS, write physical media or publish externally.
7. Prefer reusing Fedora / Fedora Security Lab work over writing anything new. Packaging a tool is the last resort (SPEC §6).

## Workstreams and ownership

| ID | Workstream | Owns | Agents |
|---|---|---|---|
| A | Foundation and shared contracts | `Makefile`, `build/`, `profiles/`, root plan integration and pinned inputs | 1 integrator |
| B | Catalog and support coverage | `tools.tsv`, source reconciliation and tier/owner register | 1 integrator |
| C | Metapackages | `packages/crosscut-tools/`, profile generation | 1 |
| D | Package maintenance | `packages/<tool>/`, proposed provenance and qualification evidence | Bounded per owner |
| E | Desktop, policy and repository access | `packages/crosscut-{repos,release,defaults,menu,extras}/` | 1 |
| F | Images, storage and installed lifecycle | `image/`, `container/`, recovery and forensic boot behavior | 1 |
| G | Independent QA and platform security | `tests/`, local automation, hardware results, forensic integrity and gate reports | Clean verification job |
| H | Documentation, release and support | `docs/`, `README.md`, channel operations, incident coordination and release records | From P0 onward |

These are roles, not staffing requirements. The owner can cover all roles and delegate work to agents. Use a clean verification run against the actual artifacts rather than trusting the building job's summary. Keep key access separate. Public distribution adds named support contacts and independent review.

## Phases

| Phase | Start condition | Exit evidence |
|---|---|---|
| P0 Foundation | Adopted design decisions | Pinned target, build proof, recovery comparison, reviewed schema and ownership |
| P1 First integration | P0 complete | Local G1–G3 on a small, explicitly scoped real system using test keys |
| P2 Workstation | P1 reviewed independently | G4 plus desktop, accessibility, hardware and performance baselines |
| P3 Catalog expansion | P1 and P2 reviewed; expand as needed | Qualified additions for personal use; complete reconciliation before full v1 |
| P4 Private release | P1 and P2 plus any selected P3 additions | Signed local snapshot, G1–G5 for the declared profile, verified update and recovery |
| P5 Optional public distribution | Separate owner decision only | Public beta and stable sign-offs; never on the private critical path |
| P6 Maintenance | Begins with the first private release | Local advisory reports, candidate refreshes, upgrade rehearsals and retirement records |

### P0 — Foundation

Run in the order shown. Keep the baseline mutable and local. A coordinates the decisions; H starts the installation and support documentation here.

| Task | Owner | Deliverable and dependencies | Verification and evidence |
|---|---|---|---|
| T0.5 | A | Select stable `RELEASEVER` and architecture **before** resolving tools, images or builder inputs [N3, A07]. | Record the upstream release reference and target. A different implicit target must not change the pinned build. |
| T0.1 | A | Define repository layout, `NAME`, `make help` and the interface in SPEC §2. Record D1–D6, shared-file owners and scope boundaries [A08, A09]. | Match help against the spec. No advertised target may silently succeed without producing its promised result. |
| T0.2 | A | Build a digest-pinned Fedora builder with mock, RPM tools, image tooling, shell checks, QEMU and OVMF. Define immutable acquisition inputs [N1, N5, N7]. | `make builder` works without a project account. Reject a changed input checksum; record builder digest and configuration. |
| T0.3 ✅ | A, F | **DONE (both arches, F44 parity spike — see `image/NOTES.md`): kiwi builds + UEFI-boots the `Xfce-Disk` appliance; no `livemedia-creator` fallback needed. aarch64 on this Mac (HVF), x86_64 on the x86_64 build host (TCG). Deferred to TG.2: real-accel + SeaBIOS/BIOS path; deferred to TF.1: the F44→F45 jump (no upstream f45 branch yet).** Original task: build the pinned upstream Xfce profile with kiwi-ng outside Koji, per arch: x86_64 live ISO; aarch64 **disk appliance (qcow2/raw) as primary** plus an aarch64 live ISO. The `Xfce-Live`/`Xfce-Disk` profiles are arch-parametric (confirmed f43/f44/rawhide), composed on a native host of that arch — aarch64 here, x86_64 on the x86_64 build host. If kiwi is blocked after a bounded attempt, evaluate the kickstart/`livemedia-creator` fallback and record the choice [F1, F3, F12]. | x86_64 ISO boots to desktop under BIOS and UEFI; aarch64 appliance boots in UTM (QEMU backend) and `qemu-system-aarch64`+HVF under UEFI. Record firmware, active Secure Boot state, aarch64 ISO size vs the ~2 GB ceiling, and the fallback decision. Repeat after branding in P1. |
| T0.4 | A | Prove a local mock dependency chain with two small real source packages and development metadata [F7, S6]. | `make repo` and a clean stock Fedora transaction succeed. An absent dependency must fail. Preserve source hashes and build logs. |
| T0.6 | F, G | Compare installed upgrade, recovery, user-data retention and support cost on the traditional baseline and an Atomic/bootc feasibility build [D5, F14]. | Record results and limitations for the same interruption scenario. A maintainer decides whether evidence warrants changing the baseline; no second edition by default. |
| T0.7 ✅ | A, B, H | **DONE (2026-12-23 — frozen in `docs/inventory-schema.md` + `tools.tsv` header): 16-col schema + validator MUSTs, source registry, top⊂default profile rules, solo maintainer=ryan, full-default/small-top private scope, test registry boundary, local-unsigned/release-signed policy (release key deferred).** Original task: freeze profile rules, personal scope, inventory schema, source mapping, initial support owners, test registry boundary and local signing policy [D1–D4, D6]. | Review eligible, excluded and unverified entries. Record reference hardware, retained inputs and owner actions. No hosting account or public identity required. |

### P1 — First integration before catalog expansion

Use one small, real set with distinct `top` and `default` manifests. Include a data package, an ordinary desktop workflow and a project update. Declare the limited scope in every report. It is not a public release. E, F and G may prepare independent components after T0.7; integrate them in dependency order.

| Task | Owner | Deliverable and dependencies | Verification and evidence |
|---|---|---|---|
| TB.0 | B | Implement the initial inventory and pinned source mappings with A and C. Distinguish planned, built, installed and functionally checked [F6, N9, A05]. | `make inventory` reports duplicates, unknown tests, missing sources and planned-but-unverified providers separately. Reject executable inventory text as a test selector. |
| TC.1 ✅ | C | After TB.0, generate profile manifests and dependency-only metapackages; version them from recorded inputs [F4, A01]. | `make spec` produces stable output on a later day. A required unresolved provider fails instead of disappearing. |
| TE.1 ✅ | E | Separate repository bootstrap from distribution identity and image configuration [F5, L1, L2, A02]. | Inspect the dependency closure and verify generic identity on the branded image. The repository package alone must not change host identity. |
| TE.2 ✅ | E | Set service/socket defaults, firewall, non-root accounts and narrow capture privileges [S1, S2, S3, S4, S7]. | Check actual policy on a booted guest including socket activation. Record expected client sockets and require detection of a deliberately noncompliant test fixture. |
| TE.3 ✅ | E | Generate XDG launchers, catalog and local help from the same profile as TC.1 [F8, F26, A04]. | Validate desktop entries and open them as an ordinary user. Missing targets must be reported. Never label a download-only entry installed. |
| TE.4 ✅ | E | Implement the consent-based extras workflow with Burp Suite as the first recipe, per the verified facts in SPEC §7.2 (`archive`; URL `product=desktop&type=<Linux\|LinuxArm64\|Jar>` by `uname -m`; pinned SHA256 from PortSwigger's headless API; Community unattended, Pro key dropped + user activates in-GUI) [F15, S9, L3]. | Verify list, info, consent, install, removal and refusal without acceptance, on both arches. Reject an altered download before execution. Preserve the explicit scripted-consent rule. |
| TH.0 | H, A | Prepare a private test-key repository and a second signed package version after T0.4. Follow SPEC §10 signing order [S5, S10, S12, A11]. | A clean client verifies metadata and packages and receives the update. Reject an altered RPM, stale mismatched metadata and an untrusted signer. No production key or service is needed. |
| TC.2 | C, G | After TC.1, TE.1 and TH.0, test stock Fedora with the scoped `default` set, not only `top` [F5]. | Install, update and remove. Compare release identity, desktop, enabled services and firewall policy with the initial state. Preserve administrator choices. |
| TF.1 ✅ | F | **DONE (2026-12-23): bootable aarch64 crosscut disk appliance (image/build-crosscut-appliance.sh) embeds the local repo + installs the 5 config RPMs + 18 tools; boot-tested under edk2 UEFI/HVF: boots to branded `crosscut 45 (crosscut)`, os-release id=crosscut, 0 non-loopback listeners, sshd off, firewall default zone=crosscut. Evidence + notes in image/NOTES-crosscut.md. UPDATE 2026-12-25: BOTH arches now build + UEFI-verify (x86_64 composed on the x86_64 build host); the appliance carries ~390 tools (explicit `CROSSCUT_TOOL_PKGS` + ~300 `fedora`) + 5 config RPMs + 66 extras recipes; a live-ISO builder exists (image/build-liveiso.sh). SELinux enforcing still pending an SELinux-capable builder.** Original: compose the scoped branded live image using the chosen builder and TE.1–TE.4; include installer, menu, defaults and extras explicitly [F1, F2, F3, A04]. | From a clean checkout `make iso` resolves dependencies locally. Verify desktop, branding exclusions, installer and extras launcher. Reject unintended build paths in candidate images. |
| TF.2 | F | Compose OCI `top` and CI `default` from the same inputs. Document the private read-only runtime mount [F9, A03]. | `make container`; a fresh `top` container can add the larger set via the documented mount. No permanent verification override or hidden builder dependency. |
| TG.1 | G | Profile-aware presence and functional harness for TC.2, TF.1 and TF.2 [N13, A01, A16]. | Remove an expected package from a copy: fail. Omit an unrelated package: pass. Corrupt a known output while retaining a working version command: fail. |
| TG.2 | G | Exercise branded BIOS and UEFI guests and installed posture per SPEC §9 [S14, S17, A13]. | `make test-iso`; record real Secure Boot state on UEFI, SELinux, IPv4/IPv6 TCP and UDP, actual inbound filtering, outbound baseline and local-only live credentials. |
| TF.5 | F, G | Implement installed recovery and automate encrypted/unencrypted installation, detached-media reboot, update and recovery [F27, F28, N8, A14]. | `make test-lifecycle`; interrupt a transaction and fill storage on separate clones. Verify rescue access, previous kernel, unlock, file hashes and security posture. Test every advertised major transition. |
| TG.3 | G | Implement local per-change and scheduled checks after TG.1, TG.2 and TF.5 [N2]. | Per change: builder, inventory, spec, local repo, both OCI variants and `make test`. Nightly/on demand: ISO, live and lifecycle checks. Verify failures propagate. Repeat local G1–G3 in a clean job from H's instructions. |
| TG.10 | G, E | Automate SELinux triage per SPEC §9.1 using a benign file workflow on enforcing guests [S1, S15, S17]. | Exercise working, mislabeled and ordinary permission-denied fixtures. Correlate audit evidence without treating unrelated denials as causes. Prove a packaging or label correction survives reboot and upgrade; unrelated private data stays inaccessible. No automatic policy grants. |
| TA.1 | A, G | Wire `make candidate` and local scheduling to the same targets [N16]. Start with the scoped P1 system; add P2/P3 checks as selected. | Run without a remote or interactive input. A second writer, missing signer, failed check or missing required evidence must produce a nonzero result and actionable local report without altering a good snapshot. |

### P2 — Workstation and field qualification

| Task | Owner | Deliverable and dependencies | Verification and evidence |
|---|---|---|---|
| TF.6 | F | Separate ephemeral, encrypted persistent and forensic boot modes before storage discovery [F10, F24, F25, A15]. | Demonstrate explicit unlock, mode and space indicators, full-volume recovery, upgrade preservation and warned removal. Ephemeral boot must not adopt existing persistence. |
| TG.6 | G | After TF.6, instrument disposable evidence disks through shutdown, including swap, unclean filesystems and hot-plug [S16, A15]. | `make test-field` fails on any observed evidence write even if final hashes match. Verify no automatic networking or persistence, UTC handling records and export to separate encrypted storage. Publish limits and write-blocker guidance. |
| TE.6 | E, H | Complete disconnected catalog, local installation and rescue help. Qualify optional onboarding and localization if advertised [F26, F29, N12, N14]. | A new user discovers a sample, annotates it, exports a readable report and retrieves it after reboot using only keyboard and local help. Record focus, contrast and scaling results. |
| TG.7 | G | Verify isolation claims and privacy boundaries on benign inputs. Qualify optional diagnostic, settings and workspace exports separately [S15, F31, F32, F33]. | Deny access to an unrelated private fixture where isolation is claimed. Test preview/redaction, secret exclusion, evidence exclusion and restoration for advertised exports. |
| TG.8 | G, H | Establish the owner's reference hardware and measurement protocol. Separate real and VM results [N4, N10, N11, A08]. | Record ISO and written bytes, actual USB capacity, persistence space, boot time, settled RAM and memory workflows. Retain the hardware matrix locally; qualify additional platforms before public support claims. |

**Exit:** G independently reviews G4 on the scoped image. Any evidence write blocks the forensic claim; stable v1 requires the mode. Repeat field tests with the expanded candidate.

### P3 — Catalog expansion and full integration

Run these tasks for the selected additions. Report unselected full-v1 obligations separately. Full catalog reconciliation and every stable category remain required for full v1, not for an explicitly smaller private profile.

| Task | Owner | Deliverable and dependencies | Verification and evidence |
|---|---|---|---|
| TB.1 ✅ | B | **DONE (2026-12-23): 937 unique tools reconciled from 7 pinned sources (kali 2026.4, parrot 7.5, pd 2026-12-23, sans-slingshot 2024.10, sans-sift 2026.10.19, sans-remnux v8, fsl 45) + `req` (F17/F22/F23/L3). Raw per-source snapshots in `inventory/raw/`; `build/merge-inventory.py` dedups by id and retains every source_ref; `make inventory` passes (0 hard errors). 135 FSL-provided tools pre-marked `fedora`; 802 `todo` pending TB.2/TB.3. 87 category conflicts + 45 slug merges logged in `out/inventory/merge-report.txt` for TB.3 review.** Original task: reconcile pinned Kali, Parrot, Fedora Security Lab and SANS-associated references, the project lists and every direct requirement [F6, F17, F18, F19, F21, F22, F23]. | Map each source entry to a stable ID or explicit exclusion. Retain multiple references after deduplication. Report omitted domains and missing direct requirements independently of row counts. |
| TB.2 ✅ | B | **DONE (2026-12-23): `make providers` (build/verify-providers.sh) repoqueries the pinned F45 for both arches — exact package-name match then binary-file (`*/bin/<id>`) match, no fuzzy (no false coverage). 282/937 verified `fedora` (3 x86_64-only); evidence overlay inventory/providers.tsv. 651 remain `todo` (genuine gaps, many name≠rpm needing manual resolution).** Original task: after TB.1, verify providers, architecture, filenames and ownership against the pinned Fedora target. | Preserve `dnf repoquery` evidence. A same-name but unrelated provider must not count as coverage. |
| TB.3 ✅ | B | **DONE (2026-12-23 — delivery + tiers/profiles; PROPOSED tier/profile set open for owner review): every tool classified (327 fedora, 550 pkg, 31 skip, 23 fetch, 6 equiv; 0 todo). Alternatives as `equiv`, licence blocks as `fetch` (crosscut-extras), skips carry reasons. Profiles: installable→`default` (883); flagship `top`+`core` set of 78 (owner ryan) in inventory/decisions.d/_tiers-core.tsv. Shared-dep/retirement guidance still light.** Original task: after TB.2, record tiers, accountable maintainers, delivery decisions, alternatives, external recipes, shared dependencies and retirement guidance [N9, L3, L4]. | Rank gaps by required workflows. Flag missing owners, unexplained skips, unsupported defaults and unresolved mandatory inclusions. Maintainers decide scope, not package workers. |
| TB.4 | B, G | Assign reviewed test IDs, offline and privilege declarations; tie results to the actual artifact [N13]. | Every promised application has a known-output check or recorded hardware procedure. Unknown selectors and missing results fail qualification. |
| TD.0 | D | Resolve large dependency and provenance questions before assigning batches [S6, A06]. | Record pinned source and bundled dependency checksums or an explicit blocker. A signed binary or prebuilt image is not proof of a source build. |
| TD.1 | D | Reconcile the existing F17 batch with TB.2 rather than assuming package availability. Apply the same source and review policy to versioned data [F11]. | Record verified coverage, package ownership conflicts and data provenance. Unresolved mandatory scope blocks completion. |
| TD.n ◐ | D | **UPDATE 2026-12-25: ~84 flagship `pkg` tools built from source DUAL-ARCH + mock-verified (TD waves A/B/C, superseding the 18-tool Wave A below); ~390 tools total in the appliance. ~450 non-core `pkg` tools remain unbuilt (`build/td-queue.tsv`); 10 hard tools (ghidra/metasploit-framework/…) delivered via Extras/containers instead. Owner-directed additions beyond the catalog also shipped: C2 launchers, recon/Android/web Tier-2 extras, bbrf. Wave A (2026-12-23): 18 core/top flagship pkg tools (amass naabu chisel bettercap exploitdb crunch netdiscover dirb nikto sqlmap commix recon-ng spiderfoot theharvester hashid volatility3 wifite responder); 12 deferred w/ alternatives (DEFERRED.md).** After TB.3, one reviewed source package or related small batch per worktree. Reuse shared dependencies, report results to B [F7, L4]. | Clean mock build, `rpmlint`, dependency resolution and appropriate functional evidence. Escalate blockers rather than changing shared rows or weakening tests. |
| TE.5 ◐ | E | **UPDATE 2026-12-25: 66 extras recipes ship (crosscut-extras 45-9) across archive/repo/pipx(now uv-preferred)/flatpak/7z/script/gem methods — incl. Burp (fully pinned per §7.2), Nessus, Maltego, Metasploit (arch-aware), Ghidra, the C2 frameworks, the recon/Android/web Tier-2 set, and bbrf. `check.sh` re-verifies pins. Still TODO_VERIFY (form/CF-gated, fail closed): ida-free, rainbowcrack, shellter.** After TB.3, complete applicable external recipes [F15, S9]. Known candidates beyond Burp: Nessus (direct `.rpm` + runtime activation code), Metasploit Pro (`.run` + emailed key; note Framework itself is free/BSD → packaged, not fetched), IDA Free (installer is email/form-gated → user fetches manually). Cobalt Strike and Broadcom/VMware are login/vetting-gated → document, do not automate. | `check.sh` verifies recipe coverage, vendor locations and pinned integrity nightly; a failed recipe is reported, not silently accepted. A form-gated tool's recipe must state the manual-fetch step rather than fake an automated download. |
| TF.3 | F | Recompose full live and installed profiles after required C, D and E work. | Repeat G1, G3 and G4, size and branding checks on the complete image. Early scoped results cannot substitute for final evidence. |
| TF.4 | F | Recompose both OCI profiles and qualify optional VM appliances from frozen inputs [F9, F34]. | Verify shipped `top` and CI `default` separately. Boot, update and recover any promised appliance. |
| TG.4 | G | Reconcile catalog and per-profile results after TB.4, TD work, TE.5, TF.3 and TF.4. | Qualify selected profiles independently; cover every stable category and `all` for full v1. Require zero unresolved in-scope rows and 100% core functional passes. |

Bound package concurrency by reviewer, CPU and storage capacity. Start with no more than three simultaneous builds. Do not expand the default image to resolve a test that mistakenly expects the whole repository.

### P4 — Private release and local updates

| Task | Owner | Deliverable and dependencies | Verification and evidence |
|---|---|---|---|
| TH.1 | H | Finish local install, verification, update, recovery and offline instructions. Record hardware limits and unresolved full-v1 items. | Follow the instructions on a clean guest without builder state, a hosting account or a second operator. |
| TH.5 | H, A | Automate SPEC §10: freeze inputs, sign RPMs, regenerate and sign metadata, compose and attest private artifacts [S8, S11, S12, N7, N15, A11, A12]. | Verify sums, signatures, OCI digests, per-artifact SBOM and provenance. Independently recover the package manifest. Record byte differences separately. No ordinary job receives signing credentials. |
| TH.4 | H, E | After TH.5, qualify the mounted, signed local update snapshot for G2 [F35, S10, A10]. | Clean installed, stock Fedora and OCI clients consume the snapshot. Missing media blocks only the requested local update. Attach signature and rejection results for tampering and revoked test keys; rehearse a corrective update and recovery. |
| TG.5 | G | Run G5 after TH.1, TH.5 and TH.4. Independently verify the exact private candidate against G1 profiles, G2 trust, G3 lifecycle and G4 field-use evidence. | Attach advisory and hardware reports and explicit exclusions. Missing mandatory results, evidence from a different profile or digest mismatches block selection. |
| TH.3 | H, A | Implement `make promote DIGEST=…` for an accepted private manifest only [N16]. | Verify atomic selection, repeat invocation, interrupted promotion and rejection of changed evidence. The previous good snapshot stays retrievable. Nothing is uploaded, installed on the host or written to physical media. |

### P5 — Optional public beta and stable release

| Task | Owner | Deliverable and dependencies | Verification and evidence |
|---|---|---|---|
| TH.2 | H | Only on explicit owner request, verify identity, trademark guidance, redistribution, SPDX and external terms [L1, L2, L3, L4]. | Human sign-off on the actual public candidate, not a private build. |
| TH.9 | H, E | Establish signed testing and stable channels, trust bootstrap, support windows, incident contact, public advisories and migration instructions [F16, N6, S13]. | Test the public client update path and OCI expansion without builder mounts. Rehearse withdrawal, incident response and the fix-or-mitigation deadline. |
| TG.9 | G | Independently qualify the public configuration, repeating TH.5 and G1–G5 for the advertised beta scope. Review the hardware matrix and limitations. | No release until TH.2 and TH.9 pass. Human approval publishes the tested beta to testing only. Any changed bytes require a new candidate. |
| TH.6 | H | Resolve beta findings and requalify full stable v1 before human promotion. | Every M, P and advertised option has evidence. Verify published signatures, channel resolution, support dates and `latest` against approved digests. Never rebuild after approval. |

### P6 — Continuous maintenance

| Task | Owner | Deliverable and dependencies | Verification and evidence |
|---|---|---|---|
| TH.7 | H, B, D | From the first private release schedule local upstream and advisory checks against SBOMs. Propose input changes separately from approved locks [S13, N9, N16]. | Report affected versions, viable fixes, mitigations, tier changes and retirement to the owner. Build and test selected updates locally. Public commitments and deadlines apply only after P5. |
| TF.7 | F, G | Qualify each Fedora transition before recommending it and test offline update bundles if offered [F28, F30, S17]. | Upgrade from supported installations, interrupt and recover on clones, compare data and security state. Reject altered or wrong-release bundles. Publish supported paths and limitations. |
| TH.8 | H, G | Rehearse key incidents, restoration of retained inputs and release retirement. | Recover an earlier snapshot in isolation and verify revocation and client recovery. Publish migration notices only for public releases. |

### Human checkpoints and scope limits

The owner chooses scope, trust policy, any SELinux exceptions, destructive storage actions and installation on personal hardware. Routine builds, functional checks, guest lifecycle tests, artifact comparison and advisory reporting run unattended. Keep public signing and publishing separate and explicitly approved. Additional architectures and cloud/WSL images [F12], out-of-tree drivers [F13], an Atomic edition [F14] and system-wide routing [F20] remain later work. Do not advertise optional capabilities without their corresponding checks.
