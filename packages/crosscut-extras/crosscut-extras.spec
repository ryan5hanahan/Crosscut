## crosscut-extras — user-driven post-install fetcher for licence-blocked tools
## (SPEC.md §7.1, §7.2) [F15, S9, L3].
##
## Ships one bash fetcher plus one recipe per `fetch` tool. It never runs on
## its own: the menu's single "Install extra tools" entry opens a terminal on
## `crosscut-extras list`. Install prints vendor/URL/size/licence and requires
## typed consent, verifies a pinned SHA256 (archive) or GPG fingerprint (repo)
## and fails closed BEFORE anything is executed, and asks for root only for the
## install step. crosscut never hosts or caches a vendor installer [L3].
##
## To regenerate the recipe tarball after editing extras.d/*.conf:
##   tar czf extras.d.tar.gz -C . extras.d/*.conf

Name:           crosscut-extras
# Derived from RELEASEVER; bump Release as the monotonic revision (SPEC §5).
Version:        45
Release:        11%{?dist}
Summary:        Consent-based fetcher for licence-blocked security tools

License:        MIT
BuildArch:      noarch

Source0:        crosscut-extras
Source1:        check.sh
Source2:        extras.d.tar.gz
Source3:        crosscut-extras-gui
Source4:        crosscut-extras-gui.desktop
Source5:        install-metasploit.sh
Source6:        install-rubygem.sh
Source7:        install-cewl.sh

# Fetch + verify toolchain used by the script and nightly check.
Requires:       curl
Requires:       coreutils
Requires:       tar
# repo-method recipes verify a pinned GPG key fingerprint before install.
Requires:       gnupg2
# archive-method recipes that ship a .zip (e.g. yara-forge-rules) need unzip;
# non-root installs need sudo for the install step only.
Recommends:     unzip
Recommends:     sudo
# torrent-method recipes (e.g. large rainbow-table sets) fetch via aria2.
Recommends:     aria2
# Graphical front-end (crosscut-extras-gui) is a yad checklist; CLI needs none.
Recommends:     yad

%description
User-driven, consent-based fetcher for tools whose licences forbid
redistribution, so crosscut cannot ship them (SPEC §7.1) [F15, S9, L3].

Provides `crosscut-extras {list,info,install,remove}` plus one recipe per
catalogued `fetch` tool under %{_datadir}/crosscut/extras.d. It never runs on
its own. `install` prints the vendor, source URL, download size and licence
link, then requires typed confirmation (`--accept-license` records scripted
consent). Downloads run as the invoking user; it verifies a pinned SHA256
(archive method) or a pinned vendor GPG key fingerprint (repo method) and fails
closed on any mismatch before anything is executed or installed. Root is
requested only for the install step. Burp Suite is the worked recipe (§7.2):
one edition-neutral installer, version-pinnable PortSwigger URL and pinned
SHA256.

%prep
%setup -q -c -T
tar xzf %{SOURCE2}

%build
# Nothing to compile (noarch script + plain KEY=value recipes).

%install
install -D -m 0755 %{SOURCE0} %{buildroot}%{_bindir}/crosscut-extras
install -D -m 0755 %{SOURCE1} %{buildroot}%{_libexecdir}/crosscut-extras/check.sh

# Graphical front-end + its menu launcher (TryExec-gated on yad).
install -D -m 0755 %{SOURCE3} %{buildroot}%{_bindir}/crosscut-extras-gui
install -D -m 0644 %{SOURCE4} %{buildroot}%{_datadir}/applications/crosscut-extras-gui.desktop

install -d -m 0755 %{buildroot}%{_datadir}/crosscut/extras.d
install -p -m 0644 extras.d/*.conf %{buildroot}%{_datadir}/crosscut/extras.d/

# Shipped installers for METHOD=script recipes (e.g. Metasploit source build on aarch64).
install -D -m 0755 %{SOURCE5} %{buildroot}%{_datadir}/crosscut/extras-scripts/install-metasploit.sh
install -D -m 0755 %{SOURCE6} %{buildroot}%{_datadir}/crosscut/extras-scripts/install-rubygem.sh
install -D -m 0755 %{SOURCE7} %{buildroot}%{_datadir}/crosscut/extras-scripts/install-cewl.sh

%files
%{_bindir}/crosscut-extras
%{_bindir}/crosscut-extras-gui
%{_datadir}/applications/crosscut-extras-gui.desktop
%dir %{_libexecdir}/crosscut-extras
%{_libexecdir}/crosscut-extras/check.sh
%dir %{_datadir}/crosscut
%dir %{_datadir}/crosscut/extras.d
%{_datadir}/crosscut/extras.d/*.conf
%dir %{_datadir}/crosscut/extras-scripts
%{_datadir}/crosscut/extras-scripts/*.sh

%changelog
* Fri Dec 26 2026 crosscut <noreply@crosscut.invalid> - 45-11
- Add METHOD=dnf for stock Fedora packages kept out of the base image for size
  but offered on demand (install_dnf/remove/info/installed_p via rpm -q).
- Add scap-security-guide recipe (dnf): ~826 MB OpenSCAP compliance content cut
  from the live ISO (N4); oscap scanner stays in the base, content installs here.
* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-10
- Add Signal Desktop + Telegram Desktop recipes (flatpak, Flathub).
* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-9
- Prefer uv (uv tool install, system Python) over pipx for Python extras, pipx
  fallback; installed_p detects uv-installed tools. Add bbrf (Bug Bounty Recon
  Framework) client recipe (pipx/uv, bbrf==1.3.2).
* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-8
- Tier-2 bug-bounty/pentest extras: wfuzz, capa, scoutsuite, netexec (pipx;
  netexec via git tag), and wpscan, evil-winrm, cewl (Ruby via METHOD=script +
  install-rubygem.sh/install-cewl.sh, dnf-installing the ruby toolchain on demand).
  Fix pipx installed_p to match the derived package name (==version/git specs).
* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-7
- Bug-bounty recon & Android toolkit (on-demand extras): gau, waybackurls,
  gospider, dalfox, gowitness, feroxbuster, subjack, trufflehog, gitleaks, vulnx,
  jadx, apktool, dex2jar, frida, objection, semgrep, apkleaks, arjun. Fetcher:
  tarball binary -> /usr/local/bin symlink, JAR_WRAPPER for bare jars (apktool).
* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-6
- Metasploit now arch-aware: Rapid7 repo on x86_64, native source build on aarch64
  (no ARM64 package upstream). Add METHOD=script + install-metasploit.sh
  (ruby-build 3.4.13 + pinned-commit bundle). Verified msfconsole runs on aarch64.

* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-5
- Add Merlin and Mythic C2 recipes (on-demand extras). Add .7z archive support
  (ARCHIVE_FORMAT=7z) with optional ARCHIVE_PASSWORD for Merlin's locked server .7z.

* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-4
- Regenerate extras.d.tar.gz so the WRAITH-ESP recipe is actually packaged.

* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-3
- Add WRAITH-ESP recipe (on-demand C2 browser-hook framework; fork of
  Arcanum-Sec/wraith), pinned to commit cf3d7d3 + SHA256.

* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-2
- crosscut-extras-gui: hard-wrap the header text and truncate long descriptions
  so the window fits the screen (yad --text-width / --ellipsize were ignored).

* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 45-1
- Initial crosscut-extras: consent-based fetcher (list/info/install/remove),
  fail-closed SHA256 (archive) and GPG-fingerprint (repo) verification, and
  recipes for every catalogued fetch tool. Burp Suite fully pinned per §7.2
  (version 2026.12.4); unverified recipes marked TODO_VERIFY=1.
