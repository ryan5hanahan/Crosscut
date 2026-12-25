#!/usr/bin/env bash
# Build a *crosscut* aarch64 Xfce disk appliance (qcow2/raw) with kiwi, inside
# the crosscut builder container. This is build-appliance.sh (the proven T0.3
# flow + all libkrun-VM shims) EXTENDED to integrate the crosscut distro layer:
#
#   1. a build-time <repository> for our local, UNSIGNED package repo
#      (file:///src/out/repo/aarch64 inside the container; gpgcheck off);
#   2. the SATISFIABLE crosscut package set: the 5 config RPMs + the 18 built
#      tool RPMs (NOT crosscut-default / the category metapackages, whose ~550
#      tool deps are mostly unbuilt — see NOTES-crosscut.md);
#   3. the crosscut-release swap: crosscut-release Conflicts the whole
#      fedora-release / system-release / *-logos stack and owns os-release
#      itself, so fedora-release-xfce (bootstrap) + fedora-logos are dropped and
#      crosscut-release provides system-release/identity instead.
#
# Because our RPMs are built for fc45 (python 3.15 ABI), the image base must be
# Fedora 45, not 44 — so release-version is patched 44->45 (the f44 kiwi branch
# package list resolves cleanly against f45; verified by dnf dry-run, 1853 pkgs,
# zero conflicts). This also advances the project's F45 pin. See NOTES-crosscut.md.
#
# Usage:  image/build-crosscut-appliance.sh
# Env overrides: ARCH, RELEASEVER, BRANCH, PROFILE, IMAGE_TYPE, BUILDER_IMAGE,
#                CONTAINER_ENGINE, REPO_PATH, OUT_SUFFIX.
#
# Host prerequisite (same as T0.3): podman machine ROOTFUL (kiwi needs loops).
set -euo pipefail

ARCH="${ARCH:-$(uname -m | sed 's/^arm64$/aarch64/')}"
RELEASEVER="${RELEASEVER:-45}"
BRANCH="${BRANCH:-f44}"            # only f40..f44+rawhide exist; we patch ->45
# Reproducibility: pin the kiwi descriptions to an exact commit (the branch HEAD
# moves). Override with DESC_PIN= to track the branch tip, or to bump the pin.
DESC_PIN="${DESC_PIN:-dfc49a5a10f69941179fdadd96aa6a5984f7c677}"
PROFILE="${PROFILE:-Xfce-Disk}"   # -> Xfce-Desktop + BootDiskCore (oem disk)
IMAGE_TYPE="${IMAGE_TYPE:-oem}"
ENGINE="${CONTAINER_ENGINE:-podman}"
BUILDER_IMAGE="${BUILDER_IMAGE:-crosscut-builder:${RELEASEVER}-${ARCH}}"
REPO_PATH="${REPO_PATH:-file:///src/out/repo/${ARCH}}"   # local repo, in-container
OUT_SUFFIX="${OUT_SUFFIX:-crosscut}"

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DESC="$ROOT/out/kiwi-work/fkd"                        # upstream descriptions (gitignored)
TARGET="$ROOT/out/appliance/${ARCH}-${OUT_SUFFIX}"   # kiwi output (gitignored)
mkdir -p "$ROOT/out/kiwi-work" "$TARGET"

# 1. Fetch/refresh the upstream kiwi descriptions at the chosen branch.
if [ -d "$DESC/.git" ]; then
  git -C "$DESC" fetch origin "$BRANCH"
  git -C "$DESC" checkout -q -B "$BRANCH" FETCH_HEAD
  git -C "$DESC" reset -q --hard FETCH_HEAD   # discard prior-run patches
  git -C "$DESC" clean -qfd
else
  git clone -b "$BRANCH" \
    https://pagure.io/fedora-kiwi-descriptions.git "$DESC"
fi
# Lock to the pinned commit for a reproducible image (empty DESC_PIN = branch tip).
if [ -n "$DESC_PIN" ]; then
  git -C "$DESC" checkout -q "$DESC_PIN" \
    || { echo "FATAL: cannot checkout pinned kiwi-descriptions $DESC_PIN" >&2; exit 1; }
fi
DESC_REV="$(git -C "$DESC" rev-parse --short HEAD)"
echo ">> descriptions: branch=$BRANCH rev=$DESC_REV arch=$ARCH releasever=$RELEASEVER (patched)"

# 1b. crosscut integration — patch the fresh descriptions (idempotent via the
#     git reset above). Done on the host; the files are bind-mounted into /src.
CROSSCUT_CONFIG_PKGS="crosscut-release crosscut-repos crosscut-defaults crosscut-menu crosscut-extras crosscut-artwork"
# Desktop/VM bits that onlyRequired strips but a working Xfce-in-a-VM needs:
# slick-greeter = the lightdm greeter (without it lightdm starts but renders
# nothing -> "Display output is not active"); spice-vdagent/qemu-guest-agent =
# clipboard, auto-resize and host integration under qemu/UTM.
CROSSCUT_DESKTOP_PKGS="slick-greeter spice-vdagent qemu-guest-agent yad zenity chromium flatpak pipx podman-compose minisign adw-gtk3-theme zsh zsh-autosuggestions zsh-syntax-highlighting fzf bash-completion"
# Full Fedora-packaged security-tool set (status=fedora in the catalog, validated
# to resolve on F45/aarch64). This is what makes crosscut a real Kali-equivalent
# rather than a lean spike — nmap/wireshark/john/hydra/aircrack-ng/… ~300 tools.
# Regenerate: tools.tsv status=fedora rpms, filtered by `dnf repoquery` for F45.
CROSSCUT_FEDORA_PKGS="$(tr '\n' ' ' < "$ROOT/image/crosscut-fedora.list" 2>/dev/null)"
CROSSCUT_TOOL_PKGS="aix alterx amass assetfinder base64dump-py bettercap brutespray bss ccrypt cdncheck chaos-client chaosreader chisel commix crackle crunch cut-bytes-py dirb dns2tcp dnschef dotdotpwn driftnet eapmd5pass ent evilginx exploitdb fcrackzip fierce flamingo format-bytes-py goshs hakrawler hashcat-utils hashid hex-to-bin-py hexinject instaloader interactsh katana linux-exploit-suggester maskprocessor mfcuk mfoc naabu nbtscan netdiscover nikto nishang numbers-to-string-py outguess pdtm pompem proxify pwnat rarcrack recon-ng responder sets-py shellnoob shuffledns simplehttpserver sipcrack slowhttptest spiderfoot sqlmap statsprocessor stegsnow t50 tcpstat tcpxtract theharvester tldfinder tlsx translate-py uncover unicorn-magic urlfinder volatility3 webacoo wifite wig xor-kpa-py xorstrings xortool openvpn aria2 cloudlist depx openrisk s3scanner redress godoh pdfid-py pdf-parser-py oledump-py zipdump-py emldump-py re-search-py sortcanon-py myjson-filter-py decode-vbe-py xmldump-py rtfdump-py strings-py ipwhois mail-parser emailharvester"

CC_REPO_PATH="$REPO_PATH" \
CC_RELEASEVER="$RELEASEVER" \
CC_PROFILE="$PROFILE" \
CC_PKGS="$CROSSCUT_CONFIG_PKGS $CROSSCUT_DESKTOP_PKGS $CROSSCUT_TOOL_PKGS $CROSSCUT_FEDORA_PKGS" \
python3 - "$DESC" <<'PY'
import os, sys
desc = sys.argv[1]
repo = os.environ["CC_REPO_PATH"]
rel  = os.environ["CC_RELEASEVER"]
prof = os.environ["CC_PROFILE"]
pkgs = os.environ["CC_PKGS"].split()

# -- Fedora.kiwi: F44 -> F45 base so python 3.15 ABI matches our fc45 RPMs,
#    then inject the local repository + the crosscut image-package list. --
k = os.path.join(desc, "Fedora.kiwi")
s = open(k).read()
s = s.replace("<release-version>44</release-version>",
              f"<release-version>{rel}</release-version>")
s = s.replace("<version>44</version>", f"<version>{rel}</version>")

repo_xml = (
    '\t<!-- crosscut: local UNSIGNED package repo (trusted local source). '
    'package_gpgcheck off; not carried into the booted image. -->\n'
    '\t<repository type="rpm-md" alias="crosscut-local" priority="1" '
    'package_gpgcheck="false" imageinclude="false">\n'
    f'\t\t<source path="{repo}"/>\n'
    '\t</repository>\n'
)
pkg_lines = "".join(f'\t\t<package name="{p}"/>\n' for p in pkgs)
# Drop the fedora release/logos providers so crosscut-release (Conflicts the
# whole stack; Provides system-release + fedora-release-identity) owns identity.
ignores = "".join(f'\t\t<ignore name="{n}"/>\n'
                  for n in ("fedora-release-xfce", "fedora-release", "fedora-logos"))
pkgs_xml = (
    '\t<!-- crosscut: satisfiable distro layer (5 config + 18 built tools). '
    'crosscut-default/category metapackages omitted: unbuilt tool deps. -->\n'
    '\t<!-- onlyRequired: hard deps only. plusRecommended pulls a ~1853-pkg '
    'closure that overruns the 100G builder disk; recommends are not needed '
    'for a working image. -->\n'
    f'\t<packages type="image" patternType="onlyRequired" profiles="{prof}">\n'
    f'{pkg_lines}{ignores}'
    '\t</packages>\n'
)
assert "</image>" in s
s = s.replace("</image>", repo_xml + pkgs_xml + "</image>", 1)
open(k, "w").write(s)

# Boot selinux=0: the image ships UNLABELED (the builder kernel has no SELinux),
# so an enforcing boot deadlocks PID1 on the unlabeled rootfs (PID1 "Freezing
# execution"). SELinux-enforcing is a known limitation needing a native SELinux
# builder; until then bake selinux=0 into the kernel cmdline so the appliance
# boots cleanly unattended (e.g. imported into UTM). The oem disk type's
# kernelcmdline lives in components/boot.xml (per-arch), not Fedora.kiwi.
# [STATUS limitation 1]
bootxml = os.path.join(desc, "components", "boot.xml")
b = open(bootxml).read()
if "selinux=0" not in b:
    # Also drop "rhgb quiet": plymouth graphical-boot can hold the virtio-gpu
    # framebuffer and hide the console in a VM; a plain text boot is more robust
    # and visible under qemu/UTM.
    b2 = b.replace('kernelcmdline="rhgb quiet"', 'kernelcmdline="selinux=0"')
    assert b2 != b, 'expected kernelcmdline="rhgb quiet" in components/boot.xml'
    open(bootxml, "w").write(b2)
    print(">> patched components/boot.xml (kernelcmdline -> selinux=0, dropped rhgb quiet)")

# -- teams/xfce.xml: remove fedora-release-xfce from the BOOTSTRAP phase; it
#    installs before the image transaction and would conflict with
#    crosscut-release. crosscut-release installs late, in the image phase. --
x = os.path.join(desc, "teams", "xfce.xml")
t = open(x).read()
needle = '\t\t<package name="fedora-release-xfce"/>\n'
assert needle in t, "bootstrap fedora-release-xfce line not found; descriptions changed"
t = t.replace(needle, "")
open(x, "w").write(t)
print(">> patched Fedora.kiwi (F45 base + local repo + %d crosscut pkgs) and "
      "teams/xfce.xml (dropped bootstrap fedora-release-xfce)" % len(pkgs))
PY

# ponytail: no-SELinux-kernel shim (same as T0.3). The build VM kernel has no
# SELinux, so kiwi's build-time `setfiles` relabel fails. Neutralise it in-chroot
# and defer labeling to first boot (guest kernel has SELinux). Idempotent.
if ! grep -q "crosscut-spike-selinux-shim" "$DESC/config.sh"; then
  grep -v '^exit 0$' "$DESC/config.sh" > "$DESC/config.sh.new"
  cat >> "$DESC/config.sh.new" <<'SHIM'

# crosscut-spike-selinux-shim
sfp="$(command -v setfiles 2>/dev/null || echo /usr/sbin/setfiles)"
printf '#!/bin/sh\nexit 0\n' > "$sfp" && chmod +x "$sfp"
: > /.autorelabel
# crosscut-posture: apply systemd presets NOW (rootfs is writable during the
# image build). At firstboot the rootfs is read-only and preset-all fails
# ("Failed to preset ...: Read-only file system"), which left desktop/network
# daemons listening. Running it here bakes the crosscut 85-preset disables
# (sshd/cups/avahi/rpcbind/nfs/wsdd/sssd/homed/ModemManager/networkd/...) into
# the image so no non-loopback listeners come up by default [S1-S3].
systemctl preset-all --preset-mode=enable-disable 2>/dev/null || true

# crosscut-firstboot: reach the graphical greeter on first boot. The interactive
# first-boot account services (systemd-homed-firstboot, initial-setup) hang on a
# console that isn't rendered until graphical.target, deadlocking
# multi-user->graphical->lightdm so the display never comes up ("Display output
# is not active"). Mask them and ship a default admin account so slick-greeter
# appears and can be logged into. The firewalld default-DROP zone + sshd-off
# posture mean these creds are not remotely reachable; CHANGE THEM after login.
systemctl mask systemd-homed-firstboot.service initial-setup.service initial-setup-text.service 2>/dev/null || true
# systemd-networkd-wait-online is a no-op on this NetworkManager-managed system
# but times out (~90s), stalling graphical.target/boot. Mask it (NM provides its
# own wait-online); the greeter already starts before it, this just cleans boot.
systemctl mask systemd-networkd-wait-online.service 2>/dev/null || true
if ! id crosscut >/dev/null 2>&1; then
  useradd -m -G wheel -c crosscut -s /bin/bash crosscut
  echo 'crosscut:crosscut' | chpasswd
fi

# Rootless podman: newuidmap/newgidmap need CAP_SETUID/CAP_SETGID to set up the
# user namespace. Fedora ships these as FILE CAPABILITIES (security.capability
# xattr), but our image build syncs the rootfs with --xattrs stripped (the
# no-SELinux builder kernel can't relabel; see the rsync shim below), so those
# caps are lost and every rootless container (labs + IR/SIEM stacks) dies with
# "newuidmap: write to uid_map failed: Operation not permitted / should have
# setuid or have filecaps setuid". The setuid bit is a plain mode bit — it
# survives the xattr-less rsync — and satisfies both binaries, which are designed
# to run setuid-root (they still enforce the /etc/sub[ug]id allocations). [F-labs]
for b in /usr/bin/newuidmap /usr/bin/newgidmap; do [ -e "$b" ] && chmod u+s "$b"; done
# Place the enhanced zshrc (zsh owns /etc/skel/.zshrc, so crosscut-defaults ships
# it privately; copy it over the stub here, post-transaction — no RPM conflict).
if [ -f /usr/share/crosscut-defaults/skel.zshrc ]; then
  install -m 0644 /usr/share/crosscut-defaults/skel.zshrc /etc/skel/.zshrc
  install -m 0644 -o crosscut -g crosscut /usr/share/crosscut-defaults/skel.zshrc /home/crosscut/.zshrc
fi

# Volatility 3 — core memory-forensics framework. Fedora's old python-volatility
# is retired and there is no F45 python3-volatility3, so install it from PyPI via
# pipx into a global prefix (/opt/pipx, bins in /usr/local/bin) so `vol` is on
# PATH for every user. Verified-or-fail: "included" must mean included.
echo "== Crosscut: installing Volatility 3 via pipx =="
for try in 1 2 3; do
  PIPX_HOME=/opt/pipx PIPX_BIN_DIR=/usr/local/bin pipx install volatility3 && break
  echo "  volatility3 pipx attempt $try failed; retrying…"; sleep 3
done
test -x /usr/local/bin/vol || { echo "FATAL: volatility3 (vol) not installed after pipx"; exit 1; }
# Login: bypass the display manager entirely. lightdm's PAM set is broken in this
# image (/etc/pam.d/lightdm and lightdm-greeter are not shipped, so the greeter
# only limps via PAM 'other' and autologin never fires; the slick-greeter entry
# is also unreadable). Instead: boot to multi-user, agetty-autologin crosscut on
# tty1, and start Xfce with startx. This uses /etc/pam.d/login (present) and needs
# no display manager. Default-DROP firewall + sshd-off keep the box non-remote;
# the user changes the default password in-session (reminder below).
ln -sf /dev/null /etc/systemd/system/lightdm.service   # mask: never start a greeter
systemctl set-default multi-user.target 2>/dev/null || true

# agetty autologin for crosscut on tty1.
mkdir -p /etc/systemd/system/getty@tty1.service.d
cat > /etc/systemd/system/getty@tty1.service.d/autologin.conf <<'GETTY'
[Service]
ExecStart=
ExecStart=-/sbin/agetty --autologin crosscut --noclear %I $TERM
GETTY
# Also autologin on the serial console (ttyAMA0 on aarch64 virt) — a VM may
# present either the graphical VT or the serial console, so cover both.
mkdir -p /etc/systemd/system/serial-getty@ttyAMA0.service.d
cat > /etc/systemd/system/serial-getty@ttyAMA0.service.d/autologin.conf <<'SGETTY'
[Service]
ExecStart=
ExecStart=-/sbin/agetty --autologin crosscut --keep-baud 115200,57600,38400,9600 %I $TERM
SGETTY

# Start Xfce when crosscut lands on tty1 (console login only), via startx.
cat > /home/crosscut/.bash_profile <<'BP'
[ -f ~/.bashrc ] && . ~/.bashrc
# Auto-start Xfce on the console login (any local, non-SSH, non-X login shell —
# the session may land on tty1 or a serial/pts console in a VM, so don't pin tty1).
if [ -z "${DISPLAY:-}" ] && [ -z "${SSH_CONNECTION:-}" ] && [ -z "${SSH_TTY:-}" ]; then
    exec startx
fi
BP
echo 'exec startxfce4' > /home/crosscut/.xinitrc
chown crosscut:crosscut /home/crosscut/.bash_profile /home/crosscut/.xinitrc
chmod 0644 /home/crosscut/.bash_profile /home/crosscut/.xinitrc

# Desktop look: Tela-dark icon theme (vinceliuice/Tela-icon-theme, not in Fedora)
# installed at compose from a pinned release, + a dark Xfce default (adw-gtk3-dark
# GTK theme + Tela-dark icons). Icons are cosmetic -> warn, don't fail the build.
echo "== Crosscut: installing Tela icon theme =="
TELA_TGZ=$(mktemp)
if curl -fsSL --proto '=https' -o "$TELA_TGZ" \
     "https://github.com/vinceliuice/Tela-icon-theme/archive/refs/tags/2026-07-07.tar.gz" \
   && echo "6b8c28f637067a15551459ab90e6720c5aba1215b777b6f1f506fea188a1ddf9  $TELA_TGZ" | sha256sum -c - >/dev/null 2>&1; then
  TELA_DIR=$(mktemp -d)
  tar -xzf "$TELA_TGZ" -C "$TELA_DIR" --strip-components=1
  ( cd "$TELA_DIR" && ./install.sh -d /usr/share/icons >/dev/null 2>&1 ) || echo "WARNING: Tela install.sh failed"
  rm -rf "$TELA_DIR"
else
  echo "WARNING: Tela download/verify failed; keeping default icons"
fi
rm -f "$TELA_TGZ"

# Xfce default appearance: dark GTK theme + Tela-dark icons, shipped in skel so
# every account (and the crosscut user) gets it.
XSET_REL=".config/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml"
for base in /etc/skel /home/crosscut; do
  mkdir -p "$base/$(dirname "$XSET_REL")"
  cat > "$base/$XSET_REL" <<'XSET'
<?xml version="1.0" encoding="UTF-8"?>
<channel name="xsettings" version="1.0">
  <property name="Net" type="empty">
    <property name="ThemeName" type="string" value="adw-gtk3-dark"/>
    <property name="IconThemeName" type="string" value="Tela-dark"/>
  </property>
</channel>
XSET
done

# Bottom dock (xfce4 panel-2): add a Root Terminal launcher next to the terminal.
# Ship a full xfce4-panel.xml (same structure as /etc/xdg/.../panel/default.xml)
# in skel + the crosscut user, so the dock carries a one-click red root console.
# plugin-19 = launcher -> crosscut-root-terminal.desktop; inserted after the
# normal-terminal launcher (plugin 13) in panel-2's order.
PANEL_REL=".config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml"
for base in /etc/skel /home/crosscut; do
  mkdir -p "$base/$(dirname "$PANEL_REL")"
  cat > "$base/$PANEL_REL" <<'PANEL'
<?xml version="1.0" encoding="UTF-8"?>
<channel name="xfce4-panel" version="1.0">
  <property name="configver" type="int" value="2"/>
  <property name="panels" type="array">
    <value type="int" value="1"/>
    <value type="int" value="2"/>
    <property name="dark-mode" type="bool" value="true"/>
    <property name="panel-1" type="empty">
      <property name="position" type="string" value="p=6;x=0;y=0"/>
      <property name="length" type="uint" value="100"/>
      <property name="position-locked" type="bool" value="true"/>
      <property name="icon-size" type="uint" value="16"/>
      <property name="size" type="uint" value="26"/>
      <property name="plugin-ids" type="array">
        <value type="int" value="1"/>
        <value type="int" value="2"/>
        <value type="int" value="3"/>
        <value type="int" value="4"/>
        <value type="int" value="5"/>
        <value type="int" value="6"/>
        <value type="int" value="7"/>
        <value type="int" value="8"/>
        <value type="int" value="9"/>
        <value type="int" value="10"/>
      </property>
    </property>
    <property name="panel-2" type="empty">
      <property name="autohide-behavior" type="uint" value="1"/>
      <property name="position" type="string" value="p=10;x=0;y=0"/>
      <property name="length" type="uint" value="1"/>
      <property name="position-locked" type="bool" value="true"/>
      <property name="size" type="uint" value="48"/>
      <property name="plugin-ids" type="array">
        <value type="int" value="11"/>
        <value type="int" value="12"/>
        <value type="int" value="13"/>
        <value type="int" value="19"/>
        <value type="int" value="14"/>
        <value type="int" value="15"/>
        <value type="int" value="16"/>
        <value type="int" value="17"/>
        <value type="int" value="18"/>
      </property>
    </property>
  </property>
  <property name="plugins" type="empty">
    <property name="plugin-1" type="string" value="applicationsmenu"/>
    <property name="plugin-2" type="string" value="tasklist">
      <property name="grouping" type="uint" value="1"/>
    </property>
    <property name="plugin-3" type="string" value="separator">
      <property name="expand" type="bool" value="true"/>
      <property name="style" type="uint" value="0"/>
    </property>
    <property name="plugin-4" type="string" value="pager"/>
    <property name="plugin-5" type="string" value="separator">
        <property name="style" type="uint" value="0"/>
    </property>
    <property name="plugin-6" type="string" value="systray">
        <property name="square-icons" type="bool" value="true"/>
    </property>
    <property name="plugin-7" type="string" value="separator">
      <property name="style" type="uint" value="0"/>
    </property>
    <property name="plugin-8" type="string" value="clock"/>
    <property name="plugin-9" type="string" value="separator">
      <property name="style" type="uint" value="0"/>
    </property>
    <property name="plugin-10" type="string" value="actions"/>
    <property name="plugin-11" type="string" value="showdesktop"/>
    <property name="plugin-12" type="string" value="separator"/>
    <property name="plugin-13" type="string" value="launcher">
      <property name="items" type="array">
        <value type="string" value="xfce4-terminal-emulator.desktop"/>
      </property>
    </property>
    <property name="plugin-19" type="string" value="launcher">
      <property name="items" type="array">
        <value type="string" value="crosscut-root-terminal.desktop"/>
      </property>
    </property>
    <property name="plugin-14" type="string" value="launcher">
      <property name="items" type="array">
        <value type="string" value="xfce4-file-manager.desktop"/>
      </property>
    </property>
    <property name="plugin-15" type="string" value="launcher">
      <property name="items" type="array">
        <value type="string" value="xfce4-web-browser.desktop"/>
      </property>
    </property>
    <property name="plugin-16" type="string" value="launcher">
      <property name="items" type="array">
        <value type="string" value="xfce4-appfinder.desktop"/>
      </property>
    </property>
    <property name="plugin-17" type="string" value="separator"/>
    <property name="plugin-18" type="string" value="directorymenu"/>
  </property>
</channel>
PANEL
done
chown -R crosscut:crosscut /home/crosscut/.config

# Xorg.wrap otherwise refuses startx with "Only console users are allowed to run
# the X server" + "Couldn't get a file descriptor referring to the console"
# (the console/VT handoff is off in this VM). Let any local user start X, with
# root rights so Xorg can grab the VT — fine for a single-user appliance.
mkdir -p /etc/X11
printf 'allowed_users=anybody\nneeds_root_rights=yes\n' > /etc/X11/Xwrapper.config

# One-time desktop reminder to change the default password.
mkdir -p /etc/xdg/autostart
cat > /etc/xdg/autostart/crosscut-passwd-reminder.desktop <<'RMND'
[Desktop Entry]
Type=Application
Name=crosscut: change your password
Exec=sh -c 'notify-send -u critical "crosscut security" "Default login is crosscut / crosscut. Change it now: open a terminal and run  passwd" 2>/dev/null || true'
Terminal=false
X-GNOME-Autostart-enabled=true
RMND

# One-time welcome / posture panel on first login (crosscut-welcome self-disables
# via a per-user flag file after it is shown once; re-show from the Crosscut menu).
cat > /etc/xdg/autostart/crosscut-welcome.desktop <<'WELC'
[Desktop Entry]
Type=Application
Name=Crosscut Welcome
Exec=sh -c 'sleep 4; crosscut-welcome'
Terminal=false
X-GNOME-Autostart-enabled=true
WELC
exit 0
SHIM
  mv "$DESC/config.sh.new" "$DESC/config.sh"
fi

VOLZ=":z"; [ "$ENGINE" = podman ] || VOLZ=""

# 2. Build inside the builder (same shims as T0.3; see image/NOTES.md).
mkdir -p "$ROOT/out/kiwi-cache"   # persist kiwi's shared RPM cache across runs
$ENGINE run --rm --privileged -v "$ROOT:/src$VOLZ" \
  -v "$ROOT/out/kiwi-cache:/var/cache/kiwi$VOLZ" -w /src "$BUILDER_IMAGE" bash -euo pipefail -c '
  # Pre-create loop nodes so kiwi/losetup find them (machine /dev is not udev-populated).
  losetup -f >/dev/null 2>&1 || true
  for i in $(seq 0 15); do [ -e /dev/loop$i ] || mknod -m660 /dev/loop$i b 7 "$i"; done
  [ -e /dev/mapper/control ] || dmsetup version >/dev/null 2>&1 || true
  mkdir -p /dev/mapper
  for i in $(seq 0 15); do [ -e /dev/mapper/loop$i ] || ln -s /dev/loop$i /dev/mapper/loop$i; done

  # rsync-xattr shim (no-SELinux machine kernel): drop --xattrs so kiwi can sync.
  cat > /usr/local/bin/rsync <<"RSYNC"
#!/bin/bash
args=(); for a in "$@"; do case "$a" in --xattrs|-X) ;; *) args+=("$a");; esac; done
exec /usr/bin/rsync "${args[@]}"
RSYNC
  chmod +x /usr/local/bin/rsync

  # Back the build area with a real block device (ext4 on loop): bind mount is
  # virtiofs (no xattrs) and overlayfs breaks grub2-editenv canonicalisation.
  build=/var/tmp/kiwi-appliance
  umount "$build" 2>/dev/null || true
  rm -rf "$build" /var/tmp/kiwi-build.ext4; mkdir -p "$build"
  truncate -s 40G /var/tmp/kiwi-build.ext4
  mkfs.ext4 -q /var/tmp/kiwi-build.ext4
  bdev=$(losetup -f); mknod -m660 "$bdev" b 7 "${bdev##*loop}" 2>/dev/null || true
  losetup "$bdev" /var/tmp/kiwi-build.ext4
  mount "$bdev" "$build"

  # kpartx mapper (no udev -> partx leaves no /dev/loopNpM nodes).
  mkdir -p /etc
  printf "mapper:\n  part_mapper: kpartx\n" > /etc/kiwi.yml

  cd /src/out/kiwi-work/fkd
  kiwi-ng --logfile stdout --type='"$IMAGE_TYPE"' --profile='"$PROFILE"' \
       --kiwi-file=Fedora.kiwi \
       system build --description . --target-dir "$build"

  # Copy out the image + manifests + log (not the multi-GB unpacked root tree).
  dest=/src/out/appliance/'"$ARCH"'-'"$OUT_SUFFIX"'
  mkdir -p "$dest"
  find "$build" -maxdepth 1 -type f \
       \( -name "*.raw" -o -name "*.qcow2" -o -name "*.vmdk" -o -name "*.xz" \
          -o -name "*.packages" -o -name "*.verified" -o -name "*.log" \) \
       -exec cp -v {} "$dest/" \;
  ls -lh "$dest"
'

echo ">> artifacts in $TARGET:"
ls -lh "$TARGET" | grep -vE '^total|build/' || true
