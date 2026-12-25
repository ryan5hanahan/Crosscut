Name:           crosscut-menu
Version:        45
Release:        1%{?dist}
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
%dir %{_datadir}/crosscut
%{_datadir}/crosscut/stacks
%dir %{_sysconfdir}/xdg/menus/applications-merged
%{_sysconfdir}/xdg/menus/applications-merged/crosscut.menu
%dir %{_datadir}/crosscut-menu
%{_datadir}/crosscut-menu/gen.sh

%changelog
* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 45-1
- Initial menu, launchers and offline catalog generated from tools.tsv [F8, F26]
