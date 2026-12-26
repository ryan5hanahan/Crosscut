# crosscut — build status & reviewer's guide

**crosscut** is a Fedora-45 security-workstation spin (a Kali-equivalent built on Fedora: RPM/dnf/SELinux/systemd). This doc is the entry point for a complete review: what exists, what's verified, how to build/boot it, and the honest limitations.

## TL;DR — verified this far
- **919-tool catalog** (`tools.tsv`), every tool classified, reproducible from pinned sources.
- **Package layer**: 7 config RPMs (release/repos/defaults/menu/extras/artwork + selftest) + metapackages + **84 tools built from source**, **dual-arch** → aarch64 and x86_64 repos both at **160 RPMs**.
- **aarch64 disk appliance** (UTM/QEMU), branded, secure-by-default, **boot-verified** (qemu+edk2):
  - Boots **unattended** (`selinux=0` baked into the kernel cmdline — see limitation 1); `id=crosscut`, crosscut logo + Crosscut Cascades wallpaper.
  - **0 non-loopback listeners** confirmed on the booted guest (`ss -tulpnH`): sshd off, firewalld default-DROP zone, and ~45 server-daemon units masked (IKE strongSwan/libreswan, httpd/mariadb/ntpd/snmp/sslh/PCP that the full tool set drags in, plus the telemetry daemons abrt*/packagekit/fwupd/geoclue). Only loopback services (resolved/chrony/cups/tor/redsocks/brltty) listen.
  - Boots to a working **slick-greeter** login (default user `crosscut`/`crosscut`, wheel; change after login) then Xfce; branded wallpaper + logo.
  - Carries **~390 tools** (84 built + ~300 Fedora: nmap/wireshark/john/hydra/aircrack-ng/ettercap/…) + VPN clients (openvpn, openconnect, wireguard-tools — NetworkManager has native WireGuard support) + aria2 + chromium + `java-latest-openjdk-headless` (JRE for the Android static-analysis Extras jadx/apktool/dex2jar); **3666 packages** total, 28 GB raw.
- **x86_64 live ISO** (F45) — boots a `crosscut 45` live session with the same posture.
- **Optional/licensed extras**: `crosscut-extras` consent-based fetcher — **66 recipes** (crosscut-extras 45-9) across archive(SHA256)/repo(GPG)/pipx/flatpak/7z/script/gem/torrent methods, fail-closed — + a `yad` GUI installer; wordlists via `/usr/share/wordlists` + `$WORDLISTS`/`$SECLISTS` (SecLists pinned & installable; rainbow-tables torrent recipe). The fetcher now prefers **uv** (`uv tool install`, system Python) over pipx for Python tools, pipx as fallback.
- **Bug-bounty tracks** (owner-directed, beyond original v1 scope): engagement/BB-workspace scaffolding (`crosscut-engagement`), C2 launchers under Crosscut▸C2 (Sliver/Metasploit/Merlin/Mythic/Empire+Starkiller/WRAITH-ESP; `crosscut-fw` runtime firewall), recon/Android/web **Tier-2** extras, offline **playbooks** (`crosscut-playbooks` + a shipped redirectors doc), **bbrf** (pipx/uv client + CouchDB stack), and `infra/` Terraform/OpenTofu modules (all validated): **interactsh**, **xsshunter**, **recon-vps**, **recon-fleet** (secrets stay in gitignored `*.tfvars`).

## Full stable v1 — honest open gaps
The appliance is fully usable for the owner's **private daily-use profile** now. For **full stable v1** per REQUIREMENTS/SPEC, these mandatory items are not yet done:
- **F24** forensic live mode — enforcement **built** (crosscut-defaults 45-3: `crosscut-forensic.service`, gated on the `crosscut.forensic` kernel cmdline, `swapoff` + `blockdev --setro` every disk before local-fs/swap + stops NetworkManager/udisks; udev rule write-blocks hot-plugged disks). **Pending:** a dedicated GRUB entry on the live ISO and the qemu zero-write verification (`make test-field`, TG.6). **F10/F25** ephemeral + encrypted-persistent USB sessions — not yet built.
- **P4 release engineering** — RPM/metadata **signing**, SBOM, signed-snapshot update path (G2) and provenance (G5) — not started (release key deferred).
- **SELinux enforcing** — still boots `selinux=0` (needs an SELinux-capable builder).
- **TB.4** per-tool known-output test IDs and **TG.4** final profile reconciliation (zero unresolved in-scope rows, 100% core passes).
- **TG.8 / N4** reference-hardware size/boot/RAM baselines; live-ISO size vs the ≤5 GB target.
- Catalog long tail: ~450 `pkg` tools still unbuilt (`build/td-queue.tsv`) — allowed to be partial for a private profile, required for full v1.
- **Rootless podman works in the image**: `newuidmap`/`newgidmap` are installed setuid-root (`chmod u+s` at image build) so the Security Labs containers and the IR/SIEM `podman-compose` stacks run. Fedora ships those binaries with `cap_setuid`/`cap_setgid` as file-capability xattrs, which don't survive the xattr-stripping build rsync; the setuid mode bit does, and the binaries still enforce `/etc/subuid`/`/etc/subgid`. Verified `-rwsr-xr-x` in the built image.
- **QA harness** (`tests/`); G1 install validated in clean Fedora; appliance boot-tested across 3 rounds (evidence in `out/appliance/aarch64-crosscut/boot-serial-*`).

## Layout (see SPEC.md §2 for the full contract)
| Path | What |
|---|---|
| `tools.tsv` | the catalog (16-col schema, `docs/inventory-schema.md`) |
| `inventory/raw/` + `aliases.tsv` + `providers.tsv` + `decisions.d/` | reproducible inputs; `build/merge-inventory.py` regenerates `tools.tsv` |
| `build/inventory.py` | `make inventory` validator |
| `packages/crosscut-{release,repos,defaults,menu,extras,artwork,tools}/` | config + branding + metapackage RPMs (extras = consent fetcher + GUI) |
| `packages/<tool>/` | gap tools packaged from source (one dir each) |
| `image/build-crosscut-appliance.sh` | aarch64 disk appliance builder |
| `image/build-liveiso.sh` | x86_64 live ISO builder |
| `image/build-crosscut-appliance-selinux.sh` | enforcing variant (needs a native SELinux builder) |
| `tests/` | QA harness (smoke, checks, boot-test, automation) |
| `build/td-queue.tsv` | remaining tools to package, prioritized |

## Build (local-first; build tools run in the pinned container)
- `make help` — targets. `make builder` — the pinned Fedora build container.
- `make inventory` — validate the catalog + emit manifests/gaps.
- `make repo` — chain-build all `packages/` into `out/repo/<arch>` (mock + createrepo_c).
- `make providers` — verify Fedora providers against the pinned F45 target.
- aarch64 builds on this Mac (podman/libkrun, rootful); **x86_64 builds on the x86_64 build host** (docker/colima). One arch per host; no cross-build.
- Images: `image/build-crosscut-appliance.sh` (aarch64), `image/build-liveiso.sh` (x86_64). Boot-test under qemu + UEFI; evidence in `out/appliance/*` / `out/liveiso/*`.

## Secure-by-default posture (S1–S3, S7)
`crosscut-defaults` ships: a default-DROP firewalld zone set as default; systemd presets disabling listening services, applied at image-build via `preset-all`; **masks** (symlink to `/dev/null`, which beats any vendor preset) for the stragglers a preset-disable can't stop — rpcbind/avahi (activation-based) and the IKE daemons strongSwan (charon) + libreswan (pluto, `ipsec.service`), which otherwise bind UDP 500/4500; LLMNR/mDNS off; non-root `dumpcap` capture (wireshark group + file caps); umask 027; and a NetworkManager drop-in that randomizes the MAC per connection for Wi-Fi and Ethernet (opsec — an operator is often *on* the client's network; overridable per-connection for captive portals / DHCP reservations). **Result verified on the booted appliance: 0 non-loopback listeners** (`ss -tulpnH`), 3 boot-test rounds. SELinux: see limitation 1.

The default-DROP zone also blocks the **inbound** connections offensive work needs (reverse-shell/C2 callbacks, payload-delivery servers, Responder/ntlmrelayx). The opt-in `crosscut-fw` command opens ports **at runtime only** — `crosscut-fw offense` (common handler ports 443/4444/8080/80/53/445/1337), `crosscut-fw listen <port>[/proto]` (one port), `crosscut-fw status`, `crosscut-fw lockdown` (reload → back to default-DROP) — so a reboot always returns to the secure baseline. Default posture is unchanged. The C2/exploitation launchers use it automatically: `crosscut-fw with <ports> -- <cmd>` opens ports, runs the tool and reverts them on exit (Metasploit/Merlin/Empire); labs/Mythic/WRAITH open on start and revert on stop/reboot.

## Known limitations / reconcile items (honest)
1. **SELinux ships unlabeled → `selinux=0` is baked into the appliance kernel cmdline.** The libkrun build VM has no SELinux, so kiwi's relabel is shimmed off and the rootfs is unlabeled; booting enforcing deadlocks PID1, so `selinux=0` is baked (via `components/boot.xml`) and the image boots cleanly. Enforcing needs a **native SELinux builder** (`build-crosscut-appliance-selinux.sh` on an applehv/bare-metal/Koji builder).
2. **Tool coverage** — the appliance now installs the full F45-packaged security set (~300 `fedora` tools) + the 84 source-built `pkg` tools = **~390 tools**. The remaining ~450 `pkg` tools (unbuilt) are tracked in `build/td-queue.tsv` (build them faster with `make rpm-parallel PKGS=… JOBS=N`; gcc-15 legacy-C needs `-Wno-error=…`/`-fcommon`/`autoreconf`). Heavy/licensed items (Burp, ZAP, mitmproxy, Metasploit, SecLists, rainbow tables) come via `crosscut-extras` (CLI + yad GUI). A recent round adds pinned/SHA256-verified (or pipx) **bug-bounty recon + Android/APK** CLI Extras that land on PATH: recon/web (gau, waybackurls [x86_64 only], gospider, dalfox, gowitness, feroxbuster, subjack), secrets (trufflehog, gitleaks — also scan APKs), CVE (vulnx = renamed cvemap), Android static (jadx/jadx-gui, apktool, dex2jar — Java, use the base-image JRE), dynamic/SAST (frida, objection, semgrep), apkleaks and arjun. The fetcher now auto-symlinks a `BIN_NAME` archive binary onto `/usr/local/bin` and writes a `java -jar` wrapper for a bare-`.jar` tool (`JAR_WRAPPER`, apktool). A **Tier-2 web/pentest round** then fills the gaps not already baked in (the web flagships sqlmap/nikto/dirb/commix/amass/recon-ng/theharvester/etc. are already in the `pkg` set): wfuzz, capa (`flare-capa`), scoutsuite, netexec/nxc (pipx; netexec from its pinned git tag — no PyPI release) and the Ruby trio wpscan, evil-winrm, cewl via the `script` method (`install-rubygem.sh`/`install-cewl.sh` dnf-install the Ruby toolchain on demand, so no compiler is baked into the image). Also fixed the pipx `installed_p` check to match the derived package name (it was comparing the full `name==version`/git spec against `pipx list`). bloodhound, autopsy, plaso, bulk-extractor stay deferred (container / heavy forensics). LinkFinder/SecretFinder were evaluated but not shipped (not cleanly pipx-installable; katana covers JS crawling, trufflehog/gitleaks cover secrets). **Metasploit's extra is arch-aware**: Rapid7 ships no aarch64 package/container/binary, so it uses the GPG-signed Rapid7 RPM repo on x86_64 and a native source build on aarch64 (new `script` method → shipped `install-metasploit.sh`, which compiles Ruby 3.4.13 into a private prefix, clones MSF at a pinned commit, bundle-installs, and puts `msfconsole`/`msfvenom`/`msfdb` on PATH — verified running natively). This is the general dual-arch pattern: tools without an upstream ARM64 artifact are built from source on aarch64. The catalog's `c2` category tools (`status=pkg`) are **not built as RPMs**; C2 comes via Extras + launchers under **Crosscut ▸ C2**: Sliver (minisign-verified), Metasploit, **WRAITH-ESP** (browser-hook framework, fork of Arcanum-Sec/wraith, pinned commit + SHA256, `crosscut-wraith`), **Merlin** (pinned v2.2.2 server binaries via the new `7z`/`ARCHIVE_PASSWORD` fetch, `crosscut-merlin`), **Mythic** (pinned v3.4.0.5 source, `crosscut-mythic` builds `mythic-cli` in a container, runs via rootless podman), **PowerShell Empire** (`bcsecurity/empire` v7.1.0 image pinned by digest via rootless podman, `crosscut-empire`) serving the **Starkiller** web UI (`crosscut-starkiller` → `http://localhost:1337`; Starkiller is Empire's GUI, not a standalone app). **Havoc** is deferred (no releases, source-build only).
3. **Live ISO** had non-loopback listeners (live-session services) in an earlier build; it now installs the same `crosscut-defaults` (IKE/rpcbind/avahi masks) — re-verify with a boot dump after the next ISO rebuild.
4. **Large vendored `Source0` tarballs** (e.g. exploitdb 45 MB) bloat git — candidates for fetch-at-compose.
5. **`rainbowcrack-tables`** extras recipe is `needs-pin` (no authoritative magnet to pin blindly; leads: freerainbowtables, DEF CON DDV). **SecLists** is pinned/installable but re-pin on version bump (GitHub source archives aren't byte-stable).

## Provenance
All build/boot claims in `image/NOTES*.md` are quoted from captured qemu serial logs. Nothing is asserted without evidence; deferrals carry a reason + alternative.
