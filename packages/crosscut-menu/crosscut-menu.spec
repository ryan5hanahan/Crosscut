Name:           crosscut-menu
Version:        45
Release:        18%{?dist}
Summary:        XDG application menu, launchers and offline catalog for crosscut

License:        MIT
BuildArch:      noarch

# Generated menu tree (gen.sh reads the catalog tools.tsv and emits this).
# Shipped pre-generated so the RPM build needs no access to the repo root:
# mock copies only this package dir as its sources. Regenerate with gen.sh.
Source0:        menudata.tar.gz
Source1:        gen.sh
Source2:        crosscut-launch
Source3:        crosscut-lab
Source4:        crosscut-stack
Source5:        stacks.tar.gz
Source6:        crosscut-root-terminal
Source7:        crosscut-fw
Source8:        crosscut-wraith
Source9:        crosscut-engagement
Source10:       crosscut-welcome
Source11:       crosscut-merlin
Source12:       crosscut-mythic
Source13:       crosscut-empire
Source14:       crosscut-starkiller
Source15:       crosscut-metasploit
Source16:       crosscut-playbooks
Source17:       playbooks-docs.tar.gz

# The one "Install extra tools" entry drives crosscut-extras (default image,
# separate package). Soft dep: the menu is useful without it, the entry just
# TryExec-gates itself on crosscut-extras being present.
Recommends:     crosscut-extras

%description
XDG menu structure for crosscut [SPEC §7, F8, F26]. Provides one top-level
"crosscut" menu with a submenu per catalogue category (SPEC §5), a .desktop
launcher per catalogued security tool generated from tools.tsv, and a single
consent-based "Install extra tools" entry.

Each launcher surfaces the tool's support tier, required privileges and
connectivity requirement, and is searchable offline. Launchers never advertise
a missing executable as installed: each carries TryExec=<command>, so the
desktop environment only shows a tool as runnable when its binary is present
(available-but-not-installed tools appear inert, not installed) [F26].

%prep
%setup -q -c -T
tar xzf %{SOURCE0}

%build
# Nothing to compile; the menu tree is pre-generated (see gen.sh).

%install
install -d %{buildroot}%{_datadir}/desktop-directories
install -m 0644 menudata/desktop-directories/*.directory \
        %{buildroot}%{_datadir}/desktop-directories/

install -d %{buildroot}%{_datadir}/applications
install -m 0644 menudata/applications/*.desktop \
        %{buildroot}%{_datadir}/applications/

install -d %{buildroot}%{_sysconfdir}/xdg/menus/applications-merged
install -m 0644 menudata/xdg/menus/applications-merged/crosscut.menu \
        %{buildroot}%{_sysconfdir}/xdg/menus/applications-merged/crosscut.menu

# Ship the generator for on-target provenance / regeneration.
install -D -m 0755 %{SOURCE1} %{buildroot}%{_datadir}/crosscut-menu/gen.sh

# Launcher wrapper: keeps the terminal open and presents the tool (used by every
# generated .desktop Exec).
install -D -m 0755 %{SOURCE2} %{buildroot}%{_bindir}/crosscut-launch
install -D -m 0755 %{SOURCE3} %{buildroot}%{_bindir}/crosscut-lab

# crosscut-stack: rootless podman-compose launcher for the IR/SIEM stacks, plus
# the shipped stack templates (compose.yaml + stack.meta per stack).
install -D -m 0755 %{SOURCE4} %{buildroot}%{_bindir}/crosscut-stack
install -D -m 0755 %{SOURCE6} %{buildroot}%{_bindir}/crosscut-root-terminal
install -D -m 0755 %{SOURCE7} %{buildroot}%{_bindir}/crosscut-fw
install -D -m 0755 %{SOURCE8} %{buildroot}%{_bindir}/crosscut-wraith
install -D -m 0755 %{SOURCE9} %{buildroot}%{_bindir}/crosscut-engagement
install -D -m 0755 %{SOURCE10} %{buildroot}%{_bindir}/crosscut-welcome
install -D -m 0755 %{SOURCE16} %{buildroot}%{_bindir}/crosscut-playbooks
install -d %{buildroot}%{_datadir}/crosscut/playbooks
tar xzf %{SOURCE17} -C %{buildroot}%{_datadir}/crosscut/playbooks
install -D -m 0755 %{SOURCE11} %{buildroot}%{_bindir}/crosscut-merlin
install -D -m 0755 %{SOURCE12} %{buildroot}%{_bindir}/crosscut-mythic
install -D -m 0755 %{SOURCE13} %{buildroot}%{_bindir}/crosscut-empire
install -D -m 0755 %{SOURCE14} %{buildroot}%{_bindir}/crosscut-starkiller
install -D -m 0755 %{SOURCE15} %{buildroot}%{_bindir}/crosscut-metasploit
install -d %{buildroot}%{_datadir}/crosscut/stacks
tar xzf %{SOURCE5} -C %{buildroot}%{_datadir}/crosscut/stacks

%files
%{_datadir}/desktop-directories/crosscut.directory
%{_datadir}/desktop-directories/crosscut-*.directory
%{_datadir}/applications/crosscut-*.desktop
%{_bindir}/crosscut-launch
%{_bindir}/crosscut-lab
%{_bindir}/crosscut-stack
%{_bindir}/crosscut-root-terminal
%{_bindir}/crosscut-fw
%{_bindir}/crosscut-wraith
%{_bindir}/crosscut-engagement
%{_bindir}/crosscut-welcome
%{_bindir}/crosscut-playbooks
%{_datadir}/crosscut/playbooks
%{_bindir}/crosscut-merlin
%{_bindir}/crosscut-mythic
%{_bindir}/crosscut-empire
%{_bindir}/crosscut-starkiller
%{_bindir}/crosscut-metasploit
%dir %{_datadir}/crosscut
%{_datadir}/crosscut/stacks
%dir %{_sysconfdir}/xdg/menus/applications-merged
%{_sysconfdir}/xdg/menus/applications-merged/crosscut.menu
%dir %{_datadir}/crosscut-menu
%{_datadir}/crosscut-menu/gen.sh

%changelog
* Fri Dec 26 2026 crosscut <noreply@crosscut.invalid> - 45-18
- crosscut-playbooks honors $PLAYBOOKS (exported by crosscut-defaults) as the
  canonical dir override (CROSSCUT_PLAYBOOKS still wins for back-compat).
* Fri Dec 26 2026 crosscut <noreply@crosscut.invalid> - 45-17
- crosscut-playbooks: add `read` subcommand (render a playbook/dir with glow in
  the terminal; glow added to the image).
* Fri Dec 26 2026 crosscut <noreply@crosscut.invalid> - 45-16
- crosscut-playbooks: add `open` subcommand + "Browse Playbooks" menu entry so
  installed playbooks are reachable from the menu (opens ~/playbooks in the file
  manager; falls back to the shipped docs).
* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-15
- Add BBRF backend stack (CouchDB 3.5.4, crosscut-stack bbrf) + menu entry under
  Crosscut; the bbrf client ships as a pipx/uv Extra.
* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-14
- Ship a crosscut-authored redirectors playbook (C2/OOB infra; domain fronting is
  dead -> redirectors) at /usr/share/crosscut/playbooks; crosscut-playbooks now
  lists + searches these baked docs (always available, no fetch).
* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-13
- crosscut-playbooks: support custom repos (add/remove, persisted to
  ~/.config/crosscut/playbooks.list; list marks builtin/custom). Fix remove
  no-op when deleting the last entry (grep -v exit code).
* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-12
- Add crosscut-playbooks: on-demand offline pentest/bug-bounty references
  (HackTricks, HackTricks-Cloud, PayloadsAllTheThings, GTFOBins, LOLBAS, OWASP
  WSTG) — shallow git clone + grep/rg search + optional http serve. Menu entry
  under Crosscut. Needs git (added to the image package list).
* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-11
- DVWA lab: run MariaDB beside DVWA in one pod (digininja/dvwa ships no DB), so it
  reaches the DB on 127.0.0.1:3306 (fixes "Connection refused" on login.php).
- Timesketch stack pre-up: fix SECRET_KEY generation aborting under pipefail
  (tr|head SIGPIPE) + UTF-8 locale yielding an empty key (LC_ALL=C).
- crosscut-lab stop/status now pod-aware.
* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-10
- wazuh stack: fully-qualify images to docker.io/wazuh/* so podman does not
  prompt for a registry (and does not pick a wrong one).
* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-9
- crosscut-engagement: add `bb <program>` bug-bounty workspace (scope/recon/
  findings/reports + report template) and a "New Bug-Bounty Program" menu entry.
* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-8
- Launchers now auto-manage the firewall: add `crosscut-fw with <ports> -- CMD`
  (opens ports, runs the tool, reverts on exit). merlin/empire/metasploit wrap
  with it (auto open+revert); mythic/wraith/labs open on start and revert on
  stop/reboot. Add crosscut-metasploit launcher (msfconsole + auto firewall).

* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-7
- Add crosscut-empire (PowerShell Empire via pinned rootless-podman image) and
  crosscut-starkiller (opens Empire's Starkiller web UI) + C2 menu entries.

* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-6
- Add crosscut-merlin and crosscut-mythic launchers + C2 menu entries (Merlin and
  Mythic install on demand via Extras). Revert panel menu to applicationsmenu so
  the nested Crosscut sub-categories show (Whisker flattened them).

* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-5
- Add crosscut-engagement (dated ~/engagements workspace scaffolder) and
  crosscut-welcome (first-run posture panel), with Crosscut menu entries.

* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-4
- Add crosscut-wraith launcher + a C2 menu entry for WRAITH-ESP (browser-hook
  framework / BeEF successor), installed on demand via Extras and run rootless.

* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-3
- Add crosscut-fw: on-demand firewall toggle (listen/offense/lockdown/status)
  so operators can catch reverse shells / host payloads past the default-DROP
  inbound zone at runtime, reverting on reboot. Menu entries under Crosscut.

* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-2
- Security Labs promoted to a top-level menu (also kept nested under Crosscut)
- Root Terminal now opens a red-profile window (OSC 10/11) like Kali's

* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 45-1
- Initial menu, launchers and offline catalog generated from tools.tsv [F8, F26]
