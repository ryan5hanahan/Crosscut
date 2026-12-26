# crosscut

**A Fedora-45-based security workstation distribution — a Kali-equivalent built the Fedora way (RPM / dnf / systemd / SELinux), shipped as signed-capable packages plus a bootable, secure-by-default appliance.**

crosscut takes the breadth of a Kali-style offensive/defensive toolset and
rebuilds it on a Fedora 45 base: every tool is a catalog entry backed by a
Fedora RPM, a from-source RPM, or a consent-gated fetch recipe. The result is a
919-tool reviewed catalog, ~160 from-source RPMs per architecture, and a branded
Xfce appliance that boots unattended with **zero non-loopback listeners**.

> **Status (2026-12-24, private v0, solo maintainer).** This is a private
> integration, not a public release. What is verified and what is still open is
> stated honestly throughout — see [Known gaps](#known-gaps). The authoritative
> status report is [`docs/STATUS.md`](docs/STATUS.md); the frozen interface
> contract is [`SPEC.md`](SPEC.md); rebuilding it from a clean clone is
> [`REPRODUCE.md`](REPRODUCE.md).

---

## Table of contents

- [What is this / status](#what-is-this--status)
- [Quick start](#quick-start)
- [Architecture: catalog → RPMs → image](#architecture-catalog--rpms--image)
- [Design decisions & rationale](#design-decisions--rationale) — the heart of this document
- [Using the appliance](#using-the-appliance)
- [Repository layout](#repository-layout)
- [Maintenance & updating](#maintenance--updating)
- [Known gaps](#known-gaps)

---

## What is this / status

crosscut is assembled in three layers, each reproducible from the one below:

1. **Catalog** — [`tools.tsv`](tools.tsv), 919 tools, every tool classified
   against a frozen 16-column schema and merged from pinned upstream sources
   (Kali, Parrot, ProjectDiscovery, SANS SIFT/REMnux/Slingshot, Fedora Security
   Lab) plus direct requirements. Status breakdown today: **308 `fedora`**
   (ship the Fedora RPM), **550 `pkg`** (build from source), **24 `fetch`**
   (licence-blocked, installed with consent), **6 `equiv`** (Fedora substitute),
   **31 `skip`**.
2. **Packages** — 7 config/branding RPMs (`crosscut-release`, `-repos`,
   `-defaults`, `-menu`, `-extras`, `-artwork`, `-selftest-lib`) plus **84 tools
   built from source so far**, built **dual-arch** → aarch64 and x86_64 repos
   each at **160 RPMs**.
3. **Images** — a branded, secure-by-default **Xfce disk appliance** (qcow2/raw,
   UTM/QEMU), **boot-verified on both arches** (aarch64 on the Apple-Silicon laptop,
   x86_64 on the x86_64 build host); plus an **x86_64 live ISO** with the same posture.

Verified this far (evidence quoted from captured qemu serial logs in
`out/appliance/*` / `image/NOTES-crosscut.md`):

- Appliance boots **unattended** to a working Xfce session; identity
  `ID=crosscut`, crosscut logo + wallpaper.
- **0 non-loopback listeners** on the booted guest (`ss -tulpnH`): sshd off,
  firewalld default-DROP zone, ~45 server-daemon units masked.
- Carries **~390 tools** (84 source-built + ~300 Fedora-packaged:
  nmap/wireshark/john/hydra/aircrack-ng/ettercap/…) across **3666 packages**,
  ~28 GB raw.
- Optional licence-blocked tools via the `crosscut-extras` consent fetcher + a
  `yad` GUI; wordlists under `/usr/share/wordlists` with `$WORDLISTS`/`$SECLISTS`.

---

## Quick start

### Build prerequisites

Build tooling (mock, kiwi-ng, dnf, createrepo_c, rpmbuild, qemu) runs **inside a
pinned Fedora builder container**, never on the host. The host needs only:

- **Apple-Silicon laptop (aarch64):** `podman` + `make`. The podman machine must
  be **rootful** (kiwi needs loop devices).
- **x86_64 build host (Intel):** `docker` via `colima` + `make`.

Each host builds its own native architecture — **there is no cross-build**. The
Makefile refuses to build an arch on the wrong host.

```sh
make help          # list targets, show the pinned build target + engine
make builder       # build the pinned Fedora builder container for this arch
```

### Build the packages

```sh
make fetch-sources # download all vendored upstream sources at pinned versions + sha256
make inventory     # validate tools.tsv, emit manifests + the provider gap list
make providers     # verify every 'fedora' tool resolves against the pinned F45 target
make repo          # chain-build all packages/ into out/repo/<arch> (mock + createrepo_c)

# build a single package, or several in parallel then index once:
make rpm PKG=sqlmap
make rpm-parallel PKGS="amass nikto bettercap" JOBS=4
```

`repo` and `iso` need `--privileged` (loop devices) — run them off any host that
holds signing keys.

### Build the appliance / ISO

```sh
image/build-crosscut-appliance.sh      # aarch64 disk appliance (needs out/repo/aarch64)
image/build-liveiso.sh                 # x86_64 live ISO (run on the x86_64 build host)
```

Artifacts land in `out/appliance/<arch>-crosscut/` and `out/liveiso/<arch>/`.
Boot-test under qemu + UEFI; serial evidence is captured alongside the image.

### Boot / import & first login

Import the `.qcow2`/`.raw` into UTM or QEMU (UEFI/edk2 firmware). The appliance
boots straight to an Xfce desktop — no installer, no greeter password prompt.

- **Default login:** `crosscut` / `crosscut` (member of `wheel`).
- **Change it immediately.** Open a terminal and run `passwd`. The default-DROP
  firewall + disabled sshd mean these credentials are not remotely reachable, but
  change them anyway.
- **First-run welcome.** On first login a one-time `crosscut-welcome` panel (yad)
  surfaces the security posture: the default-DROP firewall + `crosscut-fw` usage,
  the reminder to change the default password, MAC randomization, the SELinux
  state, and how to find tools / install Extras. It self-disables after showing
  (per-user flag `~/.config/crosscut/welcome-shown`); re-show it with
  `crosscut-welcome --force` or the "Crosscut Welcome" menu entry.

---

## Architecture: catalog → RPMs → image

```
inventory/raw/*.tsv  (pinned upstream catalogs: kali, parrot, pd, sans-*, fsl, req)
        │  + inventory/aliases.tsv  (same-tool name variants collapse to one id)
        │  + inventory/providers.tsv (Fedora RPM providers, repoquery-verified)
        │  + inventory/decisions.tsv / decisions.d/*.tsv (per-tool overrides, win last)
        ▼  build/merge-inventory.py
   tools.tsv   ── 919 tools, 16-column frozen schema (docs/inventory-schema.md)
        │  build/inventory.py   (`make inventory` — validator + manifests + gaps)
        ▼
   packages/        config + branding RPMs, metapackages, 84 from-source tools
        │  mock in the pinned builder container  →  createrepo_c
        ▼
   out/repo/<arch>  ── local unsigned package repo
        │  image/build-crosscut-appliance.sh  /  build-liveiso.sh  (kiwi-ng)
        ▼
   aarch64 appliance  +  x86_64 live ISO
```

The catalog is the single source of truth. The XDG menu, the metapackages, and
the image package lists are all derived from `tools.tsv` — nothing is hand-maintained twice.

---

## Design decisions & rationale

Many of these were hard-won against the realities of Fedora packaging, kiwi
image builds, and a no-SELinux build VM. Each states the decision, then **why**.

### 1. Secure-by-default: firewalld default-DROP + systemd *mask*, not preset-disable

**Decision.** `crosscut-defaults` ships a default-DROP firewalld zone
(`crosscut`) set as the default zone, a systemd preset (`85-crosscut-defaults.preset`)
that disables listening services, **and — crucially — masks (`ln -s /dev/null`)
~45 server-daemon units**. Result, verified on the booted appliance: **0
non-loopback listeners** (`ss -tulpnH`).

**Why mask instead of preset-disable.** A systemd *preset* only sets the
default enable/disable state — and a **vendor preset wins over ours** whenever a
package ships its own. Boot-testing proved this the hard way: with only a
preset-disable, the full ~300-tool Fedora set dragged in daemons that came up
listening anyway — first strongSwan's `charon`, then (once that was masked)
Libreswan's `pluto` on UDP 500/4500, then httpd/mariadb/ntpd/snmp/sslh/PCP as
the tool set grew. Masking symlinks the unit to `/dev/null` and **beats any
preset ordering**. Socket- and D-Bus-activated units (`rpcbind`, `avahi-daemon`)
also need masking because a disable still lets activation start them.

The masked set (~45 units) covers the IKE daemons (strongSwan, Libreswan
`ipsec.service`), network servers (httpd/nginx, mariadb/mysqld, ntpd, snmpd,
sslh, the PCP `pm*` suite, nfs-server, stunnel, iodine, nebula, argus, darkstat,
2ping, clamav onaccess) and the phone-home/maintenance daemons (abrt×7,
packagekit, fwupd, geoclue). Those server tools **stay installed** (many are
catalogued tools); the operator unmasks and starts one when actually needed.
Masking an absent unit is a harmless dangling symlink.

Also here: LLMNR/mDNS turned off in `systemd-resolved` (its stub resolver stays
on loopback `127.0.0.53` only), non-root packet capture (`wireshark` group +
`cap_net_raw,cap_net_admin` file caps on `dumpcap`), and `umask 027`.

**Opt-in escape hatch for offensive work (`crosscut-fw`).** The default-DROP
posture also blocks the *inbound* connections offensive work needs — reverse-
shell / C2 callbacks, payload-delivery servers (`python -m http.server`,
impacket `smbserver`), Responder/ntlmrelayx. `crosscut-fw` opens ports **at
runtime only**, so a reboot always returns to the secure default-DROP baseline
(important because operators are often *on* the client's network):
`crosscut-fw status`, `crosscut-fw listen <port>[/proto]` (open one port),
`crosscut-fw offense` (open the common handler ports 443, 4444, 8080, 80, 53,
445, 1337), `crosscut-fw lockdown` (`firewall-cmd --reload` — drops every
runtime-opened port, back to default-DROP). Menu entries "Firewall: Offense
Mode / Lockdown / Status" under Crosscut. The default posture is **unchanged** —
`crosscut-fw` is purely the opt-in toggle.

**Launchers manage the firewall automatically.** The C2/exploitation launchers
don't make you remember to open ports. `crosscut-fw with <ports|offense> -- <cmd>`
opens the ports, runs the tool, and **reverts exactly those ports when it exits**
(normal exit, Ctrl-C or kill) — used by **Metasploit** (`crosscut-metasploit`),
**Merlin** and **PowerShell Empire**, which auto-open the handler ports and close
them on exit. The detached ones outlive their launcher, so they open on start and
revert on their stop action or reboot: the **labs** open their port on start and
`crosscut-lab <lab> stop` closes it; **Mythic**/**WRAITH-ESP** open on start and
revert on reboot (or `crosscut-fw lockdown` after you stop them).

### 2. `selinux=0` is baked into the appliance kernel cmdline

**Decision.** The appliance kernel cmdline carries `selinux=0`, patched into the
kiwi `components/boot.xml` (per-arch oem disk cmdline — *not* `Fedora.kiwi`).

**Why.** The libkrun build VM has **no SELinux**, so kiwi's build-time `setfiles`
relabel is shimmed off and the rootfs ships with **no `security.selinux`
xattrs**. Booting that unlabeled rootfs enforcing **deadlocks PID1** (it can't
label `/run` to bootstrap, and "Freezing execution"). The two-stage autorelabel
recovery was boot-tested and does *not* work either: labels don't persist on a
fully-unlabeled rootfs, so stage-2 enforcing still freezes. **Build-time
labeling is the only fix, and it needs a native-SELinux builder.** Until that
exists (`image/build-crosscut-appliance-selinux.sh`, to run on an
applehv/bare-metal/Koji builder), `selinux=0` lets the appliance boot cleanly;
everything else (identity, firewall, 0 listeners, tools) holds. This is the
single largest known gap — see [Known gaps](#known-gaps).

### 3. Login via getty autologin + startx, not a display manager

**Decision.** The appliance boots to `multi-user.target`, autologins `crosscut`
on `tty1` (and the serial console) via a `getty@` drop-in, and starts Xfce with
`startx` from `~/.bash_profile`. lightdm is masked. `Xwrapper.config` is set
`allowed_users=anybody` + `needs_root_rights=yes` so `startx` can grab the VT.

**Why.** The display-manager path was tried and abandoned. lightdm's PAM files
(`/etc/pam.d/lightdm`, `lightdm-greeter`, `lightdm-autologin`) are **not shipped
in this image**, so the greeter only limped via PAM `other`, **autologin never
fired**, and the greeter rendered as a black/unusable screen ("Display output is
not active"). Rather than reconstruct lightdm's PAM stack, crosscut bypasses the
display manager entirely: autologin uses `/etc/pam.d/login` (which *is* present)
and `startx` needs no DM. The default-DROP firewall + sshd-off posture keep the
autologin box non-remote.

### 4. `crosscut-repos` ships the Fedora base repos + GPG key

**Decision.** `crosscut-repos` ships `fedora.repo`, `fedora-updates.repo` and
the Fedora 45 primary GPG key, in addition to the (disabled-by-default) local
project repo and the crosscut key.

**Why it mattered.** `crosscut-release` is a self-contained identity package that
`Conflicts` and **displaces the entire `fedora-release` stack** to own
`os-release` (see decision 7) — and that stack includes `fedora-repos` and
`fedora-gpg-keys`. The first integrated builds therefore had a running system
with **no working repos at all**: only the disabled local repo remained, so
`dnf install`/`dnf upgrade` was impossible. Shipping the Fedora repo definitions
+ key in `crosscut-repos` restores a working update path (`gpgcheck=1`,
metalink-based). Without this, the distro could be built but never patched.

### 5. Telemetry / phone-home stripped

**Decision.** `crosscut-defaults` disables NetworkManager's periodic
connectivity-check ping, masks `abrt*` (crash reporting), `packagekit`, `fwupd`
(+ its refresh timer) and `geoclue`; `crosscut-repos` sets `countme=0` on the
Fedora repos (no weekly system-count beacon to the mirrors); and it ships managed
browser policies:
Chromium (`MetricsReportingEnabled=false`, URL-keyed anonymized data off, safe-
browsing extended reporting off, feedback surveys off) and Firefox
(`DisableTelemetry`, `DisableFirefoxStudies`, `DisablePocket`, data collection
off, "What's New"/recommendations off).

**Why.** A security workstation should not beacon. These are the default
outbound chatter sources on a stock Fedora/Xfce desktop; turning them off at the
config-RPM layer makes the posture uniform across the appliance and any host the
package is installed on.

### 6. Reproducible catalog with enforced validation

**Decision.** `tools.tsv` (919 tools, 16-column frozen schema) is **generated**
by `build/merge-inventory.py` from pinned per-source raw catalogs
(`inventory/raw/`), name-variant aliases (`aliases.tsv`), repoquery-verified
providers (`providers.tsv`) and a per-tool decision overlay
(`decisions.tsv` + `decisions.d/`) that is applied last and wins. `make
inventory` (`build/inventory.py`) enforces the schema: unique sorted ids, no
unknown enums, `status=fedora|pkg ⇒ rpm non-empty`, `fetch ⇒ licence reason +
recipe`, provider resolution is a validation failure (not a silent drop), and a
release allows no `todo`/empty rows.

**Why.** A security distro's credibility is its tool list. Deriving it from
pinned sources and failing the build on any inconsistency means "919 tools" is a
checkable claim, not a spreadsheet that drifted. The same single source of truth
feeds the menu and the metapackages, so coverage can't diverge between them.

### 7. `crosscut-release` replaces the whole fedora-release stack

**Decision.** `crosscut-release` is a self-contained identity package that
`Provides` `system-release`/`redhat-release`/`fedora-release-identity`,
`Conflicts` `fedora-release`/`generic-release`/etc., and owns both os-release
files itself (`ID=crosscut`, `ID_LIKE=fedora`).

**Why.** On Fedora 45, os-release **cannot be layered** on top of another release
package: `fedora-release-common` requires an exactly-versioned
`fedora-release-identity (= 45-NN)` that a third party can't satisfy, and
`generic-release` monolithically owns `/usr/lib/os-release`. So — exactly like
`generic-release` — the only way to own the identity is to replace the stack.
The image builders handle the swap carefully: the disk appliance drops
`fedora-release-xfce`/`-logos` from the bootstrap and installs `crosscut-release`
late in the image phase; the live ISO does the `rpm -e` / `rpm -i` swap in
`config.sh` (chroot, glibc present) because doing it in the bootstrap pushes
glibc past scriptlets that run `/bin/sh` before libc exists (exit 127), and kiwi
has no `--allowerasing` to resolve the Conflicts in the solver.

### 8. Dual-arch build model (one arch per host)

**Decision.** aarch64 builds on the Apple-Silicon laptop (`podman` + libkrun,
rootful); x86_64 builds on an Intel host (`docker` via `colima`). No
cross-build — the Makefile refuses a mismatched `ARCH`. Images are composed with
`kiwi-ng` from upstream fedora-kiwi-descriptions (the `f44` branch, patched to a
genuine F45 base). Both arches reach parity at 160 RPMs per repo.

**Why.** Cross-building RPMs and bootable images reliably is harder than owning
one native builder per arch, and a mislabelled cross-built image is a real
hazard. The project base is pinned to **Fedora 45** because the from-source tool
RPMs are `.fc45` and hard-require `python(abi)=3.15`; the kiwi `f44` branch's
package list resolves cleanly against an F45 base (verified by dnf dry-run), so
the builders patch `release-version` 44→45 rather than wait for an upstream f45
branch.

A knock-on consequence: tools with **no upstream aarch64 artifact** are built
from source on aarch64. Metasploit is the worked case — Rapid7 ships no aarch64
RPM, container, or binary, so its Extra branches by arch: the GPG-signed Rapid7
RPM repo on x86_64, versus a native source build on aarch64 (the shipped
`install-metasploit.sh`, driven by the new `script` method — see decision 9). On
aarch64 that installer compiles **Ruby 3.4.13** with `ruby-build` into a private
prefix (Fedora's system Ruby 4.0 can't build MSF's pinned gems), clones MSF at a
pinned commit, runs `bundle install`, and puts `msfconsole`/`msfvenom`/`msfdb`
wrappers on PATH — a one-time ~15–20 min, ~2 GB build, verified to run natively.

### 9. Optional / licensed Extras: consent-based, fail-closed fetcher

**Decision.** Tools whose licences forbid redistribution are **not shipped**;
they are catalogued `status=fetch` and installed on demand by `crosscut-extras`,
one bash fetcher driven by one `KEY=VALUE` recipe per tool
(`extras.d/*.conf`). crosscut never hosts or caches a vendor installer.

**Why & how.** `crosscut-extras install <tool>` prints vendor / source URL /
size / licence link, requires **typed `yes`** consent (or `--accept-license` for
recorded scripted consent), then **verifies before executing anything and fails
closed**:

- **archive** → download as the invoking user, verify a **pinned SHA256**
  (per-arch), abort on mismatch; install (root) only after. `ARCHIVE_FORMAT=7z`
  handles `.7z` payloads (7zip is in the base image), with an optional
  `ARCHIVE_PASSWORD` for AV-locked archives (Merlin's server `.7z` ships locked
  under the public password `merlin`). A tarball/zip/7z recipe with `BIN_NAME`
  auto-symlinks the extracted binary onto `/usr/local/bin`, so CLI-tool Extras
  land on PATH; a bare-`.jar` tool uses `JAR_WRAPPER` to write a `/usr/local/bin`
  wrapper that runs `java -jar <jar>` (apktool).
- **repo** → fetch the vendor GPG key, verify a **pinned fingerprint**,
  configure a `gpgcheck=1` dnf repo so dnf fails closed too.
- **script** → run a crosscut-shipped installer to build from source where
  upstream ships no artifact for the arch (e.g. Metasploit on aarch64 — see
  decision 8).
- **torrent** → fetch via `aria2`; the pinned magnet infohash makes BitTorrent
  piece-hashing self-verifying, so no separate SHA256 is needed.
- **pipx** → install into the user's own venv, **no root**.
- **flatpak** → flatpak verifies its own signatures; registers a Crosscut▸Extras
  launcher.

Root is requested **only for the install step**, never for the download. A
recipe with unverified URL/checksum carries `TODO_VERIFY=1`: it shows as
`available*` in the list and **install is refused until pinned**. There is a
`yad` GUI (`crosscut-extras-gui`) over the same engine. ~69 recipes ship today
(Burp Suite is the fully-pinned worked example; also Metasploit, Nessus, Maltego,
Ghidra, IDA Free, VS Code/VSCodium, PowerShell, SecLists, the C2 frameworks
Sliver / Merlin / Mythic / Empire, note tools, and more).

A recent round adds **bug-bounty recon and Android/APK analysis** CLI tools —
each pinned + SHA256-verified (or pipx-pinned), installed via Crosscut ▸ Extras,
landing on PATH (they are terminal tools, with no GUI menu launchers):

- **Recon / web:** gau, waybackurls (x86_64 only — no upstream arm64), gospider,
  dalfox (XSS), gowitness (web screenshots; needs Chromium), feroxbuster (content
  discovery), subjack (subdomain takeover).
- **Secrets:** trufflehog, gitleaks (both scan filesystems/archives, including APKs).
- **CVE:** vulnx (ProjectDiscovery's renamed cvemap).
- **Android static:** jadx (+ jadx-gui), apktool, dex2jar (Java tools — need a JRE,
  now in the base image: `java-latest-openjdk-headless`).
- **Android dynamic / SAST:** frida, objection, semgrep (pipx).
- **APK secrets:** apkleaks (pipx; drives jadx). **Param discovery:** arjun (pipx).

A follow-up round adds **web-app and pentest Tier-2** tools (the high-value gaps
not already baked into the image). Core web flagships — sqlmap, nikto, dirb,
commix, amass, recon-ng, theharvester, spiderfoot, naabu, responder, bettercap,
chisel, exploitdb, wifite — are already installed in the base image (`pkg` set),
so these Extras fill what was missing:

- **Web:** wpscan (WordPress; Ruby gem), wfuzz (fuzzer; pipx).
- **AD / network:** netexec/nxc (CrackMapExec successor; pipx from the pinned git
  tag, as upstream ships no PyPI release), evil-winrm (WinRM shell; Ruby gem).
- **Cloud / malware:** scoutsuite (multi-cloud audit; pipx), capa (capability
  detection; pipx, PyPI `flare-capa`).
- **Wordlists:** cewl (site-spidering generator; git tarball + bundle).

The three Ruby tools install via the new `script` method (`install-rubygem.sh` /
`install-cewl.sh`), which dnf-installs the Ruby toolchain on demand instead of
baking a compiler into every image. bloodhound, autopsy, plaso and
bulk-extractor remain deferred (container / heavy forensics — not web-focused).

These complement the recon suite already in the image (the full ProjectDiscovery
suite + ffuf, gobuster, amass, eyewitness, hakrawler, katana). LinkFinder and
SecretFinder were evaluated but **not shipped** — neither is cleanly
pipx-installable, and katana already covers JS endpoint crawling while
trufflehog/gitleaks cover secrets.

One of these is **WRAITH-ESP** — a browser-hooking framework / BeEF successor
(ryan5hanahan's fork of Arcanum-Sec/wraith), pinned to a commit archive + SHA256.
It installs its source to `/opt/wraith-esp`; the **Crosscut ▸ C2 ▸ WRAITH-ESP**
launcher (`crosscut-wraith`) copies it into `$HOME`, bridges its `docker compose`
calls to rootless **podman**, and runs its interactive `setup.sh` (container
build + operator credentials). Apache-2.0; authorized testing only.

The catalog's `c2` category tools (sliver, mythic, covenant, empire, merlin, …)
are marked `status=pkg` but are **not built as RPMs**; C2 capability is delivered
through Extras + thin launchers under **Crosscut ▸ C2** instead:

- **Sliver** — on-demand Extra (pinned, minisign-verified).
- **Metasploit** — on-demand Extra, **arch-aware** (decision 8): Rapid7's
  GPG-signed RPM repo on x86_64; a native source build on aarch64.
- **WRAITH-ESP** — the browser-hook framework above.
- **Merlin** — on-demand Extra, pinned v2.2.2 Linux server binaries (fetched via
  the new `7z`/`ARCHIVE_PASSWORD` path). Launcher `crosscut-merlin` runs
  `merlinServer` from a copy in `$HOME`.
- **Mythic** — on-demand Extra, pinned v3.4.0.5 source; launcher
  `crosscut-mythic` builds `mythic-cli` in a container (no host Go) and runs it
  via rootless podman.
- **PowerShell Empire** — the official image pinned by digest
  (`bcsecurity/empire` v7.1.0) run via rootless podman (`crosscut-empire`, pulls
  on first run); it serves the Starkiller web UI.
- **Starkiller** — `crosscut-starkiller` opens Empire's served web UI
  (`http://localhost:1337`). Starkiller is Empire's GUI, not a standalone app
  (no release binaries exist).
- **Havoc** — **deferred** (no GitHub releases; source-build only).

### 10. Menus: Crosscut + Security Labs + Incident Response, with on-demand labs & IR stacks

**Decision.** `crosscut-menu` generates (from `tools.tsv`, via `gen.sh`) **three
top-level Xfce menus** — **Crosscut**, **Security Labs** and **Incident Response**:

1. **Crosscut** — one submenu per catalog category (16 categories), a launcher
   per catalogued tool, the "Install extra tools" (Extras) entry, the "Firewall:
   Offense Mode / Lockdown / Status" entries (see decision 1), and the
   **Security Labs** submenu (duplicated here for convenience).
2. **Security Labs** — now also its own **top-level** menu (sorts alphabetically
   among the stock menus, e.g. between Office and System), while staying
   duplicated as a submenu under Crosscut: browser links (Hack The Box,
   TryHackMe, PortSwigger Academy, pwn.college, OverTheWire, VulnHub) **plus
   local container labs** — `crosscut-lab` runs deliberately-vulnerable targets
   (OWASP Juice Shop as a single container; DVWA as a two-container pod — the
   maintained `digininja/dvwa` image ships no database, so MariaDB runs beside it
   in the same pod and DVWA reaches it on `127.0.0.1:3306`) as rootless podman and
   opens the browser.
3. **Incident Response** — `crosscut-stack` stands up multi-container IR/SIEM
   stacks on demand via rootless `podman-compose`: Timesketch (one-click, with a
   pre-up hook), Wazuh, Elastic (ELK).

**Why.** Labs and IR stacks are heavy (multi-GB images), so **nothing is baked
into the base image** — they pull on first `up` and tear down with `down`.
crosscut ships its own menu, so the Fedora Security Lab `security-menus` package
(which added a redundant stock "Security Lab" top-level menu duplicating
crosscut's own categories) is excluded — marked `status=skip` in the catalog,
dropped from `image/crosscut-fedora.list`, and no longer pulled in by the
`crosscut-tools` metapackage.
Shipping them as thin launchers over on-demand containers keeps the appliance
lean while still a one-click away. Every tool launcher carries `TryExec=<cmd>` so
the desktop only shows a tool as runnable when its binary is actually present —
a launcher never advertises a missing executable as installed. Launchers run
through `crosscut-launch`, a wrapper that keeps the terminal open and presents
the tool instead of the command flashing and exiting. Stack recipes are a
two-file convention (`compose.yaml` with pinned image tags + a sourced
`stack.meta`); see `packages/crosscut-menu/stacks/CONTRACT.md`.

### 11. Volatility 3 via pipx-at-compose

**Decision.** Volatility 3 is installed into the image at kiwi `config.sh` time
via `pipx` into a global prefix (`PIPX_HOME=/opt/pipx`,
`PIPX_BIN_DIR=/usr/local/bin`), so `vol` is on PATH for every user. The build
retries and then **hard-fails** if `/usr/local/bin/vol` is absent.

**Why.** There is no F45 `python3-volatility3` RPM and the old
`python-volatility` is retired, so there is no Fedora package to install. Rather
than package the whole framework from source for one tool, it is pulled from
PyPI at image-compose time — but verified-or-fail, because "included" must mean
included.

---

## Using the appliance

- **Menus.** The panel's Applications-menu plugin is the **classic
  `applicationsmenu`**, because it preserves the nested **Crosscut**
  sub-categories (Recon / Vuln / Web / C2 / …). Whisker was tried as the default
  and reverted: it flattened the Crosscut category and hid the nested
  sub-categories. `xfce4-whiskermenu-plugin` is still installed (type-to-filter
  across the 900+ tool catalog) and can be switched to manually, but is not the
  default. Under the menu: **Crosscut** (tools by category + Extras, with
  Security Labs duplicated as a submenu and the "Firewall: …", "New Engagement",
  "New Bug-Bounty Program", "Crosscut Welcome" and red Root Terminal entries), the top-level **Security
  Labs** menu, and **Incident Response**.
- **Dock.** The bottom Xfce dock (panel-2) carries a one-click red **Root
  Terminal** launcher placed right after the normal terminal.
- **Root terminal.** The Root Terminal launcher opens a red-tinted window
  (dark-red `#2d0000` background, `#ffd6d6` foreground, title "root shell ⚠",
  like Kali's) via portable OSC 10/11 escapes — across xfce4-terminal / gnome-
  terminal / konsole / xterm — then runs `sudo -i`.
- **Firewall (offensive work).** The base image is default-DROP inbound, which
  also blocks reverse-shell / C2 callbacks and payload-delivery servers.
  `crosscut-fw offense` opens the common handler ports at runtime,
  `crosscut-fw listen <port>[/proto]` opens one, `crosscut-fw status` lists what
  is open, `crosscut-fw lockdown` reverts to default-DROP. Runtime-only — a
  reboot returns to the secure baseline.
- **MAC randomization (opsec).** NetworkManager randomizes the MAC per
  connection for both Wi-Fi and Ethernet by default, so being *on* a client's
  network doesn't burn your real hardware address. Override it per-connection in
  NetworkManager when a captive portal or DHCP reservation needs the stable MAC.
- **Engagements.** `crosscut-engagement new <client>` scaffolds
  `~/engagements/<YYYY-MM-DD>_<client>/{recon,scans,loot,evidence,notes,report}`
  plus a `NOTES.md` template; `crosscut-engagement list` and `… path <client>`
  round it out. The "New Engagement" menu entry (under Crosscut) prompts for the
  client name. Override the base dir with `$CROSSCUT_ENGAGEMENTS`.
- **Bug-bounty programs.** `crosscut-engagement bb <program>` scaffolds a
  bug-bounty tree `~/bugbounty/<program>/` — `scope/` (in-scope.txt,
  out-of-scope.txt), `recon/{subdomains,urls,ports,screenshots}`, `nuclei/`,
  `findings/`, `reports/` (with a `TEMPLATE.md` submission template), `loot/`,
  and a `SCOPE.md`. The "New Bug-Bounty Program" menu entry (under Crosscut)
  prompts for the program name. Override the base dir with `$CROSSCUT_BUGBOUNTY`.
- **Playbooks (offline references).** `crosscut-playbooks` fetches and greps
  offline copies of the big reference repos — HackTricks, HackTricks-Cloud,
  PayloadsAllTheThings, GTFOBins, LOLBAS, OWASP WSTG. On-demand (nothing baked —
  HackTricks alone is large): `crosscut-playbooks install all` shallow-clones them
  into `~/playbooks`, `… update` refreshes, `… search <term>` greps across all of
  them (the point: full-text lookup with no/untrusted internet during an
  engagement). Read them with `… read [name]` (rendered in the terminal via **glow**),
  `… open` (file manager), or `… serve` (`http://localhost:8088`); `$PLAYBOOKS`
  (exported like `$WORDLISTS`) points at the dir, so you can also browse it in Obsidian
  or any editor. Two menu entries under Crosscut: **Playbooks (offline refs)** (CLI)
  and **Browse Playbooks** (opens the folder). A crosscut-authored **redirectors**
  playbook ships baked in. **Add your own:** `crosscut-playbooks add <name> <giturl>`
  registers a custom repo (persisted to `~/.config/crosscut/playbooks.list`), and any
  plain files you drop under `$PLAYBOOKS/<dir>` are searched too.
- **Self-hosted OOB (interactsh).** `infra/interactsh/` is a Terraform/OpenTofu
  module that stands up your own interactsh server on a domain you control (AWS by
  default: EC2 + Elastic IP + Route53 subdomain delegation; pinned `interactsh-server`
  under systemd). So blind SSRF/RCE/XXE callbacks hit infrastructure you own rather
  than the shared public servers. Your domain, source IP and token live only in a
  gitignored `terraform.tfvars` (never in the repo). See `infra/interactsh/README.md`.
- **More self-hosted infra** (`infra/`, same Terraform/OpenTofu pattern, secrets stay
  in gitignored `*.tfvars`): **`xsshunter/`** — self-hosted blind-XSS collection server
  (XSS Hunter Express on a public host + domain + TLS); **`recon-vps/`** — a disposable
  clean-IP recon box preloaded with the ProjectDiscovery suite; **`recon-fleet/`** — a
  minimal axiom-style fleet (N disposable nodes + a `fleet-dispatch.sh` that splits a
  target list across them). All carry OPSEC + authorized-scope/rate-limit notes.
- **BBRF** (bug-bounty recon database): the client is an on-demand Extra
  (`crosscut-extras install bbrf`); its CouchDB backend is a stack
  (`crosscut-stack bbrf up`, menu entry "BBRF backend" under Crosscut).
- **Tools.** ~390 are present out of the box (nmap, wireshark, john, hydra,
  aircrack-ng, ettercap, sqlmap, nikto, amass, bettercap, recon-ng, wifite, …).
  Clicking a launcher opens a stay-open terminal presenting the tool.
- **Coming from Kali/Ubuntu/Arch?** `apt`, `apt-get` and `pacman` are mapped to `dnf`
  by a compatibility shim (`crosscut-pkgcompat`): `apt install X`, `apt update`
  (→ `dnf check-upgrade`, a refresh — not a surprise upgrade), `apt search`,
  `pacman -Syu`, etc. all work and **print the real dnf command** so you learn it. It
  maps verbs, not package sets — crosscut's tools come from dnf, the crosscut repo and
  Extras. `man dnf` is still the real reference.
- **Labs.** `crosscut-lab juice-shop` / `crosscut-lab dvwa`
  (`… stop` / `… status`). Rootless podman; browser opens when ready.
- **IR stacks.** `crosscut-stack timesketch up` (also `wazuh`, `elastic`); then
  `… down` / `… status` / `… logs` / `… open`. First `up` pulls multi-GB images;
  the launcher warns on low RAM and raises `vm.max_map_count` for Elastic-based
  stacks.
- **Extras.** Menu ▸ "Install extra tools" (yad GUI), or CLI:
  `crosscut-extras list` / `info <tool>` / `install <tool>` / `remove <tool>`.
- **Volatility.** `vol …` (Volatility 3, on PATH for all users).
- **Wordlists.** Kali-style `/usr/share/wordlists` (with `dirb`, and `seclists`/
  `rockyou.txt` symlinks that resolve once `crosscut-extras install seclists`
  runs). Environment: `$WORDLISTS` / `$SECLISTS`, plus CTF aliases.
- **Shell.** Enhanced zsh (autosuggestions, syntax-highlighting, fzf) is the
  default user shell; bash is fully set up too.

---

## Repository layout

| Path | What |
|---|---|
| `tools.tsv` | the catalog — 919 tools, 16-col frozen schema (`docs/inventory-schema.md`) |
| `inventory/raw/`, `aliases.tsv`, `providers.tsv`, `decisions.tsv`, `decisions.d/` | reproducible catalog inputs |
| `build/merge-inventory.py` | regenerates `tools.tsv` from the inputs above |
| `build/inventory.py` | `make inventory` validator → manifests + gap list |
| `build/parallel-build.sh`, `mock-build.sh`, `verify-providers.sh`, `Containerfile` | package build tooling |
| `build/td-queue.tsv` | remaining `pkg` tools to build, prioritized |
| `packages/crosscut-{release,repos,defaults,menu,extras,artwork,selftest-lib}/` | config + branding RPMs |
| `packages/crosscut-{tools,…}/` | metapackages + 84 from-source tool RPMs (one dir each) |
| `packages/crosscut-menu/{gen.sh,crosscut-launch,crosscut-lab,crosscut-stack,stacks/}` | menu generator, launchers, IR/SIEM stack templates (+ `CONTRACT.md`) |
| `packages/crosscut-extras/{crosscut-extras,extras.d/*.conf}` | consent fetcher + one recipe per `fetch` tool |
| `image/build-crosscut-appliance.sh` | aarch64 disk appliance builder (kiwi) |
| `image/build-liveiso.sh` | x86_64 live ISO builder (kiwi) |
| `image/build-crosscut-appliance-selinux.sh` | enforcing variant (needs a native SELinux builder) |
| `image/NOTES-crosscut.md`, `NOTES.md` | build method + captured boot evidence |
| `docs/STATUS.md` | authoritative status & reviewer's guide |
| `SPEC.md`, `REQUIREMENTS.md`, `WORKPLAN.md`, `ANALYSIS.md` | frozen interface contract + requirements + plan |
| `tests/` | QA harness (smoke, per-tool checks, boot-test, automation) |
| `Makefile` | all build targets (run inside the builder container) |

---

## Maintenance & updating

- **Add / change a tool:** edit the relevant `inventory/raw/*.tsv` or an overlay
  in `decisions.tsv` / `decisions.d/`, run `build/merge-inventory.py`, then
  `make inventory` to validate. Regenerate the menu with
  `packages/crosscut-menu/gen.sh`.
- **Build more `pkg` tools:** `make rpm-parallel PKGS="…" JOBS=N` (gcc-15 legacy-C
  often needs `-Wno-error=…` / `-fcommon` / `autoreconf`). Priorities are in
  `build/td-queue.tsv`.
- **On-host updates:** the booted system has working Fedora repos
  (via `crosscut-repos`), so `dnf upgrade` works with `gpgcheck=1`.
- **Signing:** local/private builds use **unsigned** repo metadata and images
  (the v0 posture — `make repo`/`iso` need no signer). The release path
  (`candidate`→`promote`) will require a detached GPG signature + SBOM produced
  **off** the privileged build worker; the release signing key is deferred to the
  first publication path and no key material exists in-repo yet.

---

## Known gaps

Honest about what is **not** done:

1. **SELinux enforcing.** The appliance ships unlabeled and boots `selinux=0`
   (decision 2). Enforcing needs a native-SELinux builder
   (`build-crosscut-appliance-selinux.sh`); on this laptop the applehv route is
   blocked (podman runs one VM at a time and stopping the libkrun default is
   permission-gated). **Deferred.**
2. **Tool long-tail.** ~390 tools ship (84 source-built + ~300 Fedora). The
   remaining ~450 `pkg` tools are unbuilt (tracked in `build/td-queue.tsv`). Both
   arches now build and UEFI-verify the disk appliance (x86_64 is composed on the
   x86_64 build host with `ARCH=x86_64`); the long-tail is the open item, not the
   x86_64 image.
3. **Four `TODO_VERIFY` Extras recipes** are not installable until pinned:
   `ida-free`, `rainbowcrack`, `rainbowcrack-tables` (no authoritative magnet to
   pin blindly), `shellter`. SecLists is pinned/installable but must be re-pinned
   on version bump (GitHub source archives aren't byte-stable).
4. **Live ISO posture** must be re-verified with a boot dump after the next
   rebuild — an earlier ISO had live-session listeners before it picked up the
   same `crosscut-defaults` masks.
5. **Large vendored `Source0` tarballs** (e.g. exploitdb ~45 MB) bloat git and
   are candidates for fetch-at-compose.

See [`docs/STATUS.md`](docs/STATUS.md) for the full reconcile list; all
build/boot claims trace to captured serial logs in `out/appliance/*`.
