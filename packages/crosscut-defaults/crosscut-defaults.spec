## crosscut-defaults — secure-by-default system configuration [S1-S3, S7].
## Ships systemd presets, a default-deny inbound firewalld zone, shell defaults
## and privileged-capture permissions. Contains NO identity/branding and NO
## repository definitions (those are crosscut-release and crosscut-repos).
##
## SELinux posture (S1): enforcing stays on; this package ships NO custom
## policy and performs NO policy grants or permissive toggles. Correct
## packaging and file labels are preferred, and any narrow policy change needs
## owner review. Nothing here requires one.
##
## Forensic zero-write mode (D4) is out of scope for this package.

Name:           crosscut-defaults
Version:        45
Release:        6%{?dist}
Summary:        Secure-by-default system configuration for Crosscut

License:        MIT
URL:            https://example.invalid/crosscut
BuildArch:      noarch

Source0:        85-crosscut-defaults.preset
Source1:        crosscut-wireshark.conf
Source2:        crosscut.xml
Source3:        crosscut-defaults.sh
Source4:        skel-crosscut.sh
Source5:        crosscut-resolved.conf
Source6:        skel-zshrc
Source7:        crosscut-forensic
Source8:        crosscut-forensic.service
Source9:        crosscut-forensic-ro
Source10:       60-crosscut-forensic-ro.rules
Source11:       crosscut-pkgcompat
Source12:       crosscut-no-floppy.conf

BuildRequires:  systemd-rpm-macros

# Firewall: zone is shipped here and set as default in scriptlets.
Requires:       firewalld
# setcap(8) for the dumpcap capability scriptlet.
Requires:       libcap
# Creates the 'wireshark' system group via sysusers.d.
%{?sysusers_requires_compat}

%description
System-wide secure defaults for Crosscut: systemd service/socket presets that
keep network-listening services disabled by default [S2], a default-deny
inbound firewalld zone set as the default zone [S3], restrictive shell defaults
and privileged packet-capture permissions (wireshark group plus dumpcap file
capabilities) so capture works without full root [S7]. SELinux remains
enforcing and no custom policy is shipped [S1].

%prep
# No upstream source to unpack; all inputs are packaged config files.

%build
# Nothing to build (noarch config).

%install
# systemd preset (disable listeners by default).
install -D -m 0644 %{SOURCE0} %{buildroot}%{_presetdir}/85-crosscut-defaults.preset

# Forensic zero-write enforcement (SPEC F24): script + unit + udev hot-plug rule.
install -D -m 0755 %{SOURCE11} %{buildroot}%{_bindir}/crosscut-pkgcompat
install -D -m 0644 %{SOURCE12} %{buildroot}%{_sysconfdir}/modprobe.d/crosscut-no-floppy.conf
install -D -m 0755 %{SOURCE7} %{buildroot}%{_libexecdir}/crosscut-forensic
install -D -m 0644 %{SOURCE8} %{buildroot}%{_unitdir}/crosscut-forensic.service
install -D -m 0755 %{SOURCE9} %{buildroot}%{_libexecdir}/crosscut-forensic-ro
install -D -m 0644 %{SOURCE10} %{buildroot}%{_udevrulesdir}/60-crosscut-forensic-ro.rules

# sysusers.d: 'wireshark' system group.
install -D -m 0644 %{SOURCE1} %{buildroot}%{_sysusersdir}/crosscut-wireshark.conf

# firewalld default-deny inbound zone.
install -D -m 0644 %{SOURCE2} %{buildroot}%{_prefix}/lib/firewalld/zones/crosscut.xml

# Shell defaults: system-wide umask and per-account skel snippet.
install -D -m 0644 %{SOURCE3} %{buildroot}%{_sysconfdir}/profile.d/crosscut-defaults.sh
install -D -m 0644 %{SOURCE4} %{buildroot}%{_sysconfdir}/skel/.bashrc.d/crosscut.sh
# NOTE: the zsh package already owns /etc/skel/.zshrc, so we can't ship it there
# (RPM file conflict). Ship our enhanced zshrc at a private path; the image's
# config.sh copies it over /etc/skel/.zshrc + the default user's ~/.zshrc.
install -D -m 0644 %{SOURCE6} %{buildroot}%{_datadir}/crosscut-defaults/skel.zshrc

# Mask the listeners that `disable` cannot stop: rpcbind is socket-activated and
# avahi-daemon is D-Bus-activated, so a preset-disable still lets them start.
# Masking (symlink to /dev/null) hard-off them for the no-listeners posture [S2].
install -d %{buildroot}%{_sysconfdir}/systemd/system
# The IPsec/IKE daemons are masked here too: both ship their own vendor presets
# that re-enable them, and both bind UDP 500/4500 on the wildcard. boot-test
# found strongSwan's charon, then (once that was masked) Libreswan's pluto on
# the routable address. Neither is needed on a workstation by default; mask them
# so nothing listens regardless of preset ordering [S2].
# Also mask the server daemons the full ~300-tool Fedora set drags in: a preset
# `disable` loses to their vendor presets, so boot-test found httpd/mariadb/ntpd/
# snmp/sslh/PCP listening. Masking wins over any preset. They stay installed
# (argus/darkstat/iodine/nebula/stunnel/snmp ARE catalogued tools); the operator
# unmasks + starts one when needed. Over-masking an absent unit is a harmless
# dangling symlink [S2].
for u in \
    rpcbind.service rpcbind.socket avahi-daemon.service avahi-daemon.socket \
    strongswan.service strongswan-starter.service ipsec.service \
    httpd.service httpd.socket nginx.service \
    mariadb.service mysqld.service \
    ntpd.service \
    snmpd.service snmptrapd.service \
    sslh.service sslh.socket \
    pmcd.service pmlogger.service pmproxy.service pmie.service \
    2ping.service argus.service darkstat.service \
    iodined.service iodine.service iodine-server.service iodine-client.service \
    nebula.service stunnel.service clamav-clamonacc.service nfs-server.service \
    abrtd.service abrt-journal-core.service abrt-oops.service abrt-xorg.service \
    abrt-vmcore.service abrt-pstoreoops.service abrt-bodhi.service \
    packagekit.service packagekit-offline-update.service \
    fwupd.service fwupd-refresh.service fwupd-refresh.timer geoclue.service; do
    ln -s /dev/null %{buildroot}%{_sysconfdir}/systemd/system/$u
done

# Telemetry / phone-home off [privacy]:
#  - NetworkManager's periodic connectivity check pings a Fedora URL; disable it.
install -d %{buildroot}%{_sysconfdir}/NetworkManager/conf.d
cat > %{buildroot}%{_sysconfdir}/NetworkManager/conf.d/00-crosscut-no-connectivity.conf <<'NMCC'
# crosscut: no outbound connectivity-check ping (privacy) [S2]
[connectivity]
enabled=false
NMCC
#  - MAC randomization [opsec]: a security operator is often ON the client's
#    network; don't burn the real hardware MAC. Randomize per connection for both
#    Wi-Fi and Ethernet. Override per-connection in NM if a captive portal or a
#    DHCP reservation needs the stable address.
cat > %{buildroot}%{_sysconfdir}/NetworkManager/conf.d/00-crosscut-mac-random.conf <<'NMMAC'
# crosscut: randomize MAC per connection (opsec on client networks) [S2]
[connection]
wifi.cloned-mac-address=random
ethernet.cloned-mac-address=random
[device]
wifi.scan-rand-mac-address=yes
NMMAC
#  - Browser telemetry: Chromium + Firefox managed policies disabling metrics.
install -d %{buildroot}%{_sysconfdir}/chromium/policies/managed
cat > %{buildroot}%{_sysconfdir}/chromium/policies/managed/crosscut-privacy.json <<'CRPOL'
{ "MetricsReportingEnabled": false, "SpellCheckServiceEnabled": false,
  "UrlKeyedAnonymizedDataCollectionEnabled": false, "SafeBrowsingExtendedReportingEnabled": false,
  "FeedbackSurveysEnabled": false, "DefaultBrowserSettingEnabled": false }
CRPOL
install -d %{buildroot}%{_sysconfdir}/firefox/policies
cat > %{buildroot}%{_sysconfdir}/firefox/policies/policies.json <<'FFPOL'
{ "policies": { "DisableTelemetry": true, "DisableFirefoxStudies": true,
  "DisablePocket": true, "DisableFirefoxAccounts": false,
  "DisableDefaultBrowserAgent": true, "DataCollection": { "Enabled": false },
  "UserMessaging": { "WhatsNew": false, "ExtensionRecommendations": false } } }
FFPOL
# Turn off systemd-resolved's LLMNR + multicast-DNS listeners (the stub DNS on
# 127.0.0.53 stays; it is loopback-only, not a network listener) [S2].
install -D -m 0644 %{SOURCE5} %{buildroot}%{_sysconfdir}/systemd/resolved.conf.d/crosscut.conf

# Kali-style wordlist discovery path. Tools and operators expect lists under
# /usr/share/wordlists; symlink the in-image lists plus the fetch-on-demand sets
# (seclists/rockyou dangle until `crosscut-extras install seclists` populates
# /usr/share/seclists; rockyou.txt resolves once its .tar.gz is extracted) [F8].
install -d %{buildroot}%{_datadir}/wordlists
ln -s ../dirb/wordlists %{buildroot}%{_datadir}/wordlists/dirb
ln -s ../seclists %{buildroot}%{_datadir}/wordlists/seclists
ln -s ../seclists/Passwords/Leaked-Databases/rockyou.txt \
    %{buildroot}%{_datadir}/wordlists/rockyou.txt


%pre
# Create the 'wireshark' group before files are laid down [S7].
%sysusers_create_compat %{SOURCE1}

%post
# S3: make the default-deny 'crosscut' zone the default zone. firewall-offline-cmd
# edits firewalld's on-disk config safely; this works during image compose and
# on a live host. The resulting default zone MUST be verified at runtime
# (`firewall-cmd --get-default-zone`), not assumed from this scriptlet.
if command -v firewall-offline-cmd >/dev/null 2>&1; then
    firewall-offline-cmd --set-default-zone=crosscut >/dev/null 2>&1 || :
fi

# S7: ensure dumpcap can capture without full root. wireshark-cli normally
# ships dumpcap as root:wireshark 0750 with these file capabilities; we
# reassert them idempotently in case dumpcap is present without them (e.g.
# capabilities stripped during image assembly). No-op if dumpcap is absent.
# The resulting ownership and capabilities MUST be verified at runtime
# (`getcap /usr/bin/dumpcap`), not assumed from this scriptlet.
if [ -x %{_bindir}/dumpcap ]; then
    chgrp wireshark %{_bindir}/dumpcap >/dev/null 2>&1 || :
    chmod 0750 %{_bindir}/dumpcap >/dev/null 2>&1 || :
    setcap cap_net_raw,cap_net_admin=ep %{_bindir}/dumpcap >/dev/null 2>&1 || :
fi

# apt/apt-get/pacman -> dnf compat shim for Kali/Ubuntu/Arch users. Symlinked into
# /usr/local/bin (precedes /usr/bin in PATH; avoids any file conflict with Fedora's
# real 'apt' package). Removed in %postun on full uninstall.
for n in apt apt-get pacman; do
    ln -sf %{_bindir}/crosscut-pkgcompat /usr/local/bin/$n >/dev/null 2>&1 || :
done

%postun
# On full removal (not upgrade), restore a valid default zone so firewalld is
# not left pointing at the now-absent 'crosscut' zone.
if [ $1 -eq 0 ]; then
    if command -v firewall-offline-cmd >/dev/null 2>&1; then
        firewall-offline-cmd --set-default-zone=public >/dev/null 2>&1 || :
    fi
    for n in apt apt-get pacman; do
        [ "$(readlink /usr/local/bin/$n 2>/dev/null)" = "%{_bindir}/crosscut-pkgcompat" ] && rm -f /usr/local/bin/$n || :
    done
fi

%files
%{_presetdir}/85-crosscut-defaults.preset
%{_bindir}/crosscut-pkgcompat
%{_sysconfdir}/modprobe.d/crosscut-no-floppy.conf
%{_libexecdir}/crosscut-forensic
%{_libexecdir}/crosscut-forensic-ro
%{_unitdir}/crosscut-forensic.service
%{_udevrulesdir}/60-crosscut-forensic-ro.rules
%{_sysusersdir}/crosscut-wireshark.conf
%{_prefix}/lib/firewalld/zones/crosscut.xml
%config(noreplace) %{_sysconfdir}/profile.d/crosscut-defaults.sh
%dir %{_sysconfdir}/skel/.bashrc.d
%{_sysconfdir}/skel/.bashrc.d/crosscut.sh
%dir %{_datadir}/crosscut-defaults
%{_datadir}/crosscut-defaults/skel.zshrc
# Masks (symlinks to /dev/null) — hard-off socket/D-Bus-activated listeners.
# All listener-daemon masks (symlinks to /dev/null we create in %install; this
# dir holds only our masks, so the globs own exactly them).
%{_sysconfdir}/systemd/system/*.service
%{_sysconfdir}/systemd/system/*.socket
%{_sysconfdir}/systemd/system/*.timer
# Telemetry / phone-home off (privacy)
%dir %{_sysconfdir}/NetworkManager/conf.d
%config(noreplace) %{_sysconfdir}/NetworkManager/conf.d/00-crosscut-no-connectivity.conf
%config(noreplace) %{_sysconfdir}/NetworkManager/conf.d/00-crosscut-mac-random.conf
%dir %{_sysconfdir}/chromium
%dir %{_sysconfdir}/chromium/policies
%dir %{_sysconfdir}/chromium/policies/managed
%{_sysconfdir}/chromium/policies/managed/crosscut-privacy.json
%dir %{_sysconfdir}/firefox
%dir %{_sysconfdir}/firefox/policies
%config(noreplace) %{_sysconfdir}/firefox/policies/policies.json
%dir %{_sysconfdir}/systemd/resolved.conf.d
%config(noreplace) %{_sysconfdir}/systemd/resolved.conf.d/crosscut.conf
# Kali-style /usr/share/wordlists discovery path (seclists/rockyou dangle until fetched).
%dir %{_datadir}/wordlists
%{_datadir}/wordlists/dirb
%{_datadir}/wordlists/seclists
%{_datadir}/wordlists/rockyou.txt

%changelog
* Fri Dec 26 2026 crosscut <noreply@crosscut.invalid> - 45-6
- Blacklist the legacy floppy module (modprobe.d) so VMs never show a phantom
  /dev/fd0 floppy (USB floppies unaffected).
* Fri Dec 26 2026 crosscut <noreply@crosscut.invalid> - 45-5
- Add apt/apt-get/pacman -> dnf compatibility shim (crosscut-pkgcompat) for
  Kali/Ubuntu/Arch users; translate-and-teach (prints the dnf command), symlinked
  into /usr/local/bin so it never conflicts with Fedora's apt package.
* Fri Dec 26 2026 crosscut <noreply@crosscut.invalid> - 45-4
- Export $PLAYBOOKS (offline playbooks dir) in profile.d, like $WORDLISTS/$SECLISTS.
* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-3
- Add forensic zero-write mode (SPEC F24): crosscut-forensic.service (gated on the
  crosscut.forensic kernel cmdline) swapoff + blockdev --setro every disk before
  local-fs/swap, stops NetworkManager/udisks; udev rule write-blocks hot-plugged
  disks. Inert without the flag, so safe in every image.
* Fri Dec 25 2026 crosscut <noreply@crosscut.invalid> - 45-2
- Randomize MAC per connection by default (Wi-Fi + Ethernet) for opsec on
  client networks; override per-connection in NetworkManager when needed.

* Wed Dec 23 2026 crosscut <noreply@crosscut.invalid> - 45-1
- Initial secure-by-default config package: systemd presets [S2], default-deny
  inbound firewalld zone [S3], shell defaults, and capture permissions [S7].
