#!/usr/bin/env bash
# Build the x86_64 crosscut Xfce *LIVE ISO* (the F1 release headline, SPEC §3.1
# / §8 x86_64 row) with kiwi, inside the crosscut builder container.
#
# This is the LIVE variant of image/build-appliance.sh (T0.3 disk-appliance
# spike). It drives the SAME proven kiwi flow — local repo embed, SELinux/udev
# shims for the Apple/colima container kernel, ext4-on-loop build area, kpartx
# mapper — but composes Fedora's upstream `Xfce-Live` profile (type=iso, erofs
# dmsquash live) instead of `Xfce-Disk`/oem, and layers the full crosscut
# integration on top:
#   * embed the local project repo  file:///src/out/repo/$ARCH  (gpgcheck=0)
#   * crosscut-release STACK SWAP in config.sh (NOT in the package list): the
#     upstream Xfce-Live BOOTSTRAP installs into an empty root and its rpm order
#     already puts glibc late; adding crosscut-release / <ignore>s to it pushes
#     glibc past bash+crypto-policies, whose %pre runs /bin/sh with no libc yet
#     (exit 127). So the bootstrap is left stock (proven to work), and the swap
#     runs in config.sh (chroot, glibc present): rpm -e the fedora-release/-logos
#     stack, rpm -i the staged crosscut-release -> os-release ID=crosscut
#     (SPEC F1/L1). kiwi has no --allowerasing, so the Conflicts cannot be
#     resolved in the solver anyway.
#   * install the 4 config RPMs (crosscut-defaults/-repos/-menu/-extras) + the
#     18 project tool RPMs by name in the IMAGE phase (chroot, scriptlets safe),
#     NOT the metapackages (which pull hundreds of Fedora packages). The 5th
#     config RPM, crosscut-release, is the config.sh swap above.
#   * patternType onlyRequired everywhere (install_weak_deps=False) per the
#     disk-budget guidance — NOT plusRecommended.
#   * config.sh: `systemctl preset-all` so crosscut-defaults' 85-*.preset
#     disables listeners [S2]; plus a crosscut-check one-shot that prints
#     identity/posture evidence to the console at boot.
#
# NOTE: the host (the x86_64 build host) is macOS/BSD. So only git runs on the host; ALL
# description patching runs inside the Linux builder (GNU sed/bash). The host
# git reset+clean each run makes the in-container patching idempotent.
#
# Usage:  image/build-liveiso.sh
# Env overrides: ARCH RELEASEVER BRANCH PROFILE IMAGE_TYPE BUILDER_IMAGE
#                CONTAINER_ENGINE
set -euo pipefail

ARCH="${ARCH:-$(uname -m | sed 's/^arm64$/aarch64/')}"
RELEASEVER="${RELEASEVER:-45}"
# Upstream fedora-kiwi-descriptions has no f45 branch; f44 pins release-version
# 44 and composes a genuine F44 base (same caveat as the disk appliance — see
# image/NOTES.md "Release version"). BRANCH=rawhide builds the rawhide release.
BRANCH="${BRANCH:-f44}"
PROFILE="${PROFILE:-Xfce-Live}"   # -> Xfce-Desktop + LiveInstall (BootCoreLive)
IMAGE_TYPE="${IMAGE_TYPE:-iso}"
ENGINE="${CONTAINER_ENGINE:-docker}"
BUILDER_IMAGE="${BUILDER_IMAGE:-crosscut-builder:${RELEASEVER}-${ARCH}}"

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DESC="$ROOT/out/kiwi-work/fkd"               # upstream descriptions (gitignored)
TARGET="$ROOT/out/liveiso/${ARCH}"           # kiwi output (gitignored)
REPO="$ROOT/out/repo/${ARCH}"
mkdir -p "$ROOT/out/kiwi-work" "$TARGET" "$ROOT/out/kiwi-cache"

[ -d "$REPO/repodata" ] || { echo "!! local repo missing: $REPO (run 'make repo')" >&2; exit 1; }

# 1. Fetch/refresh the upstream kiwi descriptions at the chosen branch (HOST).
#    pagure serves dumb HTTP (no shallow clone). reset+clean discards the
#    patches a previous run appended, so the in-container patching is idempotent.
if [ -d "$DESC/.git" ]; then
  git -C "$DESC" fetch origin "$BRANCH"
  git -C "$DESC" checkout -q -B "$BRANCH" FETCH_HEAD
  git -C "$DESC" reset -q --hard FETCH_HEAD
  git -C "$DESC" clean -qfd
else
  git clone -b "$BRANCH" \
    https://pagure.io/fedora-kiwi-descriptions.git "$DESC"
fi
DESC_REV="$(git -C "$DESC" rev-parse --short HEAD)"
echo ">> descriptions: branch=$BRANCH rev=$DESC_REV profile=$PROFILE type=$IMAGE_TYPE arch=$ARCH"

VOLZ=":z"; [ "$ENGINE" = podman ] || VOLZ=""

# 2+3. Patch the descriptions and build, all inside the privileged builder.
$ENGINE run --rm --privileged -v "$ROOT:/src$VOLZ" \
  -v "$ROOT/out/kiwi-cache:/var/cache/kiwi$VOLZ" -w /src "$BUILDER_IMAGE" \
  env ARCH="$ARCH" IMAGE_TYPE="$IMAGE_TYPE" PROFILE="$PROFILE" RELEASEVER="$RELEASEVER" BRANCH="$BRANCH" \
  bash -euo pipefail -c '
  cd /src/out/kiwi-work/fkd

  # ---- 2.0 release-version -> $RELEASEVER (F45). The f44 branch pins version 44,
  #          which composes an F44 base (python 3.14). The crosscut tool RPMs are
  #          .fc45 and hard-require python(abi)=3.15, so the IMAGE must be F45 or
  #          volatility3/wifite/sqlmap/nikto will not resolve. This is the
  #          project pin RELEASEVER=45 (vs the disk-appliance spike, which stayed
  #          F44 because it shipped no crosscut tools). Only patch the f44 branch
  #          literal; rawhide carries its own version. ----
  if [ "$BRANCH" = f44 ]; then
    sed -i "s#<version>44</version>#<version>${RELEASEVER}</version>#; s#<release-version>44</release-version>#<release-version>${RELEASEVER}</release-version>#" Fedora.kiwi
  fi

  # ---- 2a. embed the local project repo (gpgcheck=0) + the crosscut IMAGE
  #          packages, matched to the aarch64 appliance breadth. type="image"
  #          => installed in the chroot image phase, NOT the empty-root
  #          bootstrap, so scriptlets are safe. crosscut-release is NOT here (it
  #          conflicts with the still-present fedora-release-common); it is
  #          swapped in by config.sh.
  #          The set: 5 config RPMs (not -release) + the appliance live
  #          desktop bits MINUS slick-greeter (the live ISO autologins — no
  #          greeter/firstboot account) + the 84 built project tool RPMs + the
  #          ~301 Fedora security tools from image/crosscut-fedora.list.
  #          Fedora/desktop names are repoquery-filtered against the
  #          F$RELEASEVER/$ARCH repos and project tools are file-checked against
  #          the local repo, so one unresolvable name can never abort the
  #          ~40-minute kiwi build. ----
  CC_CONFIG="crosscut-defaults crosscut-repos crosscut-menu crosscut-extras crosscut-artwork"
  CC_DESKTOP="spice-vdagent qemu-guest-agent yad zenity chromium flatpak pipx"
  CC_TOOLS="aix alterx amass assetfinder base64dump-py bettercap brutespray bss ccrypt cdncheck chaos-client chaosreader chisel commix crackle crunch cut-bytes-py dirb dns2tcp dnschef dotdotpwn driftnet eapmd5pass ent evilginx exploitdb fcrackzip fierce flamingo format-bytes-py goshs hakrawler hashcat-utils hashid hex-to-bin-py hexinject instaloader interactsh katana linux-exploit-suggester maskprocessor mfcuk mfoc naabu nbtscan netdiscover nikto nishang numbers-to-string-py outguess pdtm pompem proxify pwnat rarcrack recon-ng responder sets-py shellnoob shuffledns simplehttpserver sipcrack slowhttptest spiderfoot sqlmap statsprocessor stegsnow t50 tcpstat tcpxtract theharvester tldfinder tlsx translate-py uncover unicorn-magic urlfinder volatility3 webacoo wifite wig xor-kpa-py xorstrings xortool cloudlist depx openrisk s3scanner redress godoh pdfid-py pdf-parser-py oledump-py zipdump-py emldump-py re-search-py sortcanon-py myjson-filter-py decode-vbe-py xmldump-py rtfdump-py strings-py ipwhois mail-parser emailharvester"
  CC_FEDORA="$(tr "\n" " " < /src/image/crosscut-fedora.list)"

  dnf repoquery --qf "%{name}\n" "*" 2>/dev/null | sort -u > /tmp/cc-avail
  cc_keep=""
  for p in $CC_CONFIG $CC_TOOLS; do
    if ls /src/out/repo/$ARCH/"$p"-[0-9]*.rpm >/dev/null 2>&1; then cc_keep="$cc_keep $p";
    else echo ">> crosscut.xml drop (no local rpm): $p"; fi
  done
  for p in $CC_DESKTOP $CC_FEDORA; do
    if grep -qxF "$p" /tmp/cc-avail; then cc_keep="$cc_keep $p";
    else echo ">> crosscut.xml drop (not in F$RELEASEVER/$ARCH): $p"; fi
  done
  {
    echo "<image>"
    printf "\t<repository type=\"rpm-md\" alias=\"crosscut-local\" package_gpgcheck=\"false\" imageinclude=\"false\">\n"
    printf "\t\t<source path=\"file:///src/out/repo/%s\"/>\n" "$ARCH"
    printf "\t</repository>\n"
    printf "\t<packages type=\"image\" patternType=\"onlyRequired\" profiles=\"Xfce-Live\">\n"
    printf "%s\n" $cc_keep | sort -u | while read -r p; do printf "\t\t<package name=\"%s\"/>\n" "$p"; done
    printf "\t</packages>\n"
    # ---- N4 size trim: delete heavy desktop recommends the base Xfce profile
    #      pulls in (none are security tools; all `dnf install`-able later). The
    #      explicit heavyweights (scap-security-guide, uhd/uhd-firmware,
    #      rr-testsuite) are dropped at source in image/crosscut-fedora.list;
    #      these are transitive deps so rpm -e them post-install.
    #      glibc-all-langpacks -> glibc-langpack-en (added to the list). Keeps:
    #      azure-cli, pandoc, chromium+firefox, qemu-user, ibus (owner choices). ----
    printf "\t<packages type=\"delete\">\n"
    for p in glibc-all-langpacks inkscape inkscape-libs mesa-vulkan-drivers \
             java-latest-openjdk-headless \
             ibus ibus-libs ibus-gtk2 ibus-gtk3 ibus-gtk4 ibus-anthy \
             ibus-anthy-python ibus-chewing ibus-hangul ibus-libpinyin ibus-m17n \
             ibus-panel ibus-setup ibus-table ibus-table-chinese \
             ibus-table-chinese-cangjie ibus-typing-booster ibus-xinit python3-ibus \
             cldr-emoji-annotation cldr-emoji-annotation-dtd \
             libreoffice-calc libreoffice-core libreoffice-data libreoffice-gtk3 \
             libreoffice-gtk4 libreoffice-help-en libreoffice-langpack-en \
             libreoffice-opensymbol-fonts libreoffice-pdfimport libreoffice-pyuno \
             libreoffice-ure libreoffice-ure-common libreoffice-writer libreoffice-x11; do
      printf "\t\t<package name=\"%s\"/>\n" "$p"
    done
    printf "\t</packages>\n"
    echo "</image>"
  } > components/crosscut.xml
  echo ">> crosscut.xml: $(grep -c "<package " components/crosscut.xml) packages"
  grep -q "components/crosscut.xml" Fedora.kiwi || \
    sed -i "s#\(\t<packages type=\"bootstrap\">\)#\t<include from=\"this://./components/crosscut.xml\"/>\n\1#" Fedora.kiwi

  # ---- 2b. stage crosscut-release.rpm into the description root/ overlay, so
  #          config.sh can rpm -i it after the bootstrap (identity swap). ----
  mkdir -p root/var/tmp/crosscut
  # Pick the BINARY rpm only: a rebuilt crosscut-release also leaves a .src.rpm
  # in the repo, so a bare *.rpm glob matches two files and cp aborts.
  ccrel=$(ls /src/out/repo/$ARCH/crosscut-release-*.rpm | grep -v "\.src\.rpm$" | head -1)
  cp -f "$ccrel" root/var/tmp/crosscut/crosscut-release.rpm

  # ---- 2c. patternType: onlyRequired on the crosscut tools only (crosscut.xml,
  #          set above), base stays plusRecommended. Flipping the whole upstream
  #          tree to onlyRequired strips gawk and breaks Fedora base scriptlets
  #          (crypto-policies %pre -> awk -> exit 127); the proven disk appliance
  #          uses plusRecommended. The disk budget is met on the x86_64 build host (42G free).
  #          [see image/NOTES.md and the build report]

  # ---- 2d. serial console + permissive SELinux on the live kernel cmdline ----
  # Image ships unlabeled (no SELinux in builder kernel), so it boots selinux=0;
  # console=ttyS0 gives headless serial capture.
  sed -i "s#kernelcmdline=\"quiet rhgb\"#kernelcmdline=\"console=tty0 console=ttyS0,115200 selinux=0\"#" components/liveinstall.xml

  # ---- 2e. config.sh crosscut steps (config.sh ends in a lone exit 0) ----
  if ! grep -q "crosscut-live-integration" config.sh; then
    grep -v "^exit 0$" config.sh > config.sh.new
    cat >> config.sh.new <<"CFG"

# crosscut-live-integration
# SELinux relabel shim: builder kernel has no SELinux, so setfiles fails.
sfp="$(command -v setfiles 2>/dev/null || echo /usr/sbin/setfiles)"
printf "#!/bin/sh\nexit 0\n" > "$sfp" && chmod +x "$sfp"

# crosscut-release STACK SWAP (SPEC F1/L1). Done here in the chroot (glibc
# present, no empty-root bootstrap ordering hazard) with rpm, since kiwi dnf5
# has no --allowerasing to resolve the crosscut-release Conflicts in the solver.
# Erase the fedora identity/logos stack, install the staged crosscut-release
# -> /usr/lib/os-release with ID=crosscut.
if [ -f /var/tmp/crosscut/crosscut-release.rpm ]; then
  rpm -e --nodeps --noscripts \
    fedora-release fedora-release-xfce fedora-release-common \
    fedora-release-identity-xfce fedora-release-identity-basic \
    fedora-logos fedora-logos-backgrounds-base 2>/dev/null || true
  # F45 rpm enforces %_pkgverify_level=all; the local RPM is unsigned (gpgcheck=0
  # repo), so drop the verify level for this one explicit install.
  rpm -i --define "_pkgverify_level none" --nodeps --replacefiles --replacepkgs /var/tmp/crosscut/crosscut-release.rpm
  rm -f /var/tmp/crosscut/crosscut-release.rpm
fi
# crosscut-release ships only os-release; restore /etc/system-release (grub2 /
# tools read it). Cosmetic for the live ISO (boots from the kiwi iso template).
ln -sf ../usr/lib/os-release /etc/system-release

# Rootless podman: newuidmap/newgidmap ship as file capabilities (xattr), but the
# rsync shim below strips --xattrs (no-SELinux builder), so caps are lost and
# rootless labs/stacks fail with "newuidmap ... Operation not permitted". The
# setuid bit is a mode bit (survives the xattr-less rsync) and satisfies both
# binaries, which run safely setuid-root (they enforce /etc/sub[ug]id). [F-labs]
for b in /usr/bin/newuidmap /usr/bin/newgidmap; do [ -e "$b" ] && chmod u+s "$b"; done

# crosscut-check: one-shot printing identity + posture evidence to the console.
cat > /usr/local/bin/crosscut-check <<"CHK"
#!/bin/bash
. /etc/os-release; echo "CROSSCUT id=$ID"
command -v amass sqlmap nikto
firewall-offline-cmd --get-default-zone
ss -tulpnH | awk "{print \$5}" | grep -vE "127\.|\[::1\]" | wc -l
getenforce
CHK
chmod +x /usr/local/bin/crosscut-check
cat > /etc/systemd/system/crosscut-check.service <<"UNIT"
[Unit]
Description=crosscut boot evidence
After=multi-user.target firewalld.service livesys.service livesys-late.service
[Service]
Type=oneshot
RemainAfterExit=yes
StandardOutput=journal+console
StandardError=journal+console
ExecStart=/usr/local/bin/crosscut-check
[Install]
WantedBy=multi-user.target
UNIT
# Ship a preset so crosscut-check SURVIVES the live boot re-running
# `systemctl preset-all` (which disables any unit not named in a preset file,
# the cause of the first-attempt symlink removal). 00- = highest precedence.
printf "enable crosscut-check.service\n" > /usr/lib/systemd/system-preset/00-crosscut-check.preset

# Root autologin on the serial console: belt-and-suspenders evidence path for
# headless capture (Fedora liveuser cannot console-login: empty password is
# denied by PAM, and root is locked). agetty --autologin needs no password.
mkdir -p /etc/systemd/system/serial-getty@ttyS0.service.d
cat > /etc/systemd/system/serial-getty@ttyS0.service.d/autologin.conf <<"GETTY"
[Service]
ExecStart=
ExecStart=-/sbin/agetty --autologin root --keep-baud 115200,38400,9600 %I vt220
GETTY

# Apply presets LAST: enables firewalld + crosscut-check, disables listeners [S2].
systemctl preset-all || true
systemctl enable crosscut-check.service || true
exit 0
CFG
    mv config.sh.new config.sh
  fi
  echo ">> patched descriptions (rev in /src)"

  # ---- 3. build environment shims (Apple/colima container kernel) ----
  losetup -f >/dev/null 2>&1 || true
  for i in $(seq 0 15); do [ -e /dev/loop$i ] || mknod -m660 /dev/loop$i b 7 "$i"; done
  mkdir -p /dev/mapper
  for i in $(seq 0 15); do [ -e /dev/mapper/loop$i ] || ln -s /dev/loop$i /dev/mapper/loop$i; done

  # rsync-xattr shim: kiwi rsync --xattrs dies on security.selinux here.
  cat > /usr/local/bin/rsync <<"RSYNC"
#!/bin/bash
args=(); for a in "$@"; do case "$a" in --xattrs|-X) ;; *) args+=("$a");; esac; done
exec /usr/bin/rsync "${args[@]}"
RSYNC
  chmod +x /usr/local/bin/rsync

  # Real block device build area (overlayfs has no xattrs; breaks grub2-editenv).
  build=/var/tmp/kiwi-liveiso
  umount "$build" 2>/dev/null || true
  # Detach any loop device left over from a previous (esp. FAILED) build: a
  # --privileged container shares the VM kernel, so losetup/mount survive the
  # --rm container and a leaked loop keeps the deleted 40G ext4 open, silently
  # eating the docker data disk until it fills (mkfs.erofs EIO). Reclaim here.
  losetup -j /var/tmp/kiwi-live.ext4 2>/dev/null | cut -d: -f1 | xargs -r -n1 losetup -d 2>/dev/null || true
  rm -rf "$build" /var/tmp/kiwi-live.ext4; mkdir -p "$build"
  truncate -s 40G /var/tmp/kiwi-live.ext4
  mkfs.ext4 -q /var/tmp/kiwi-live.ext4
  bdev=$(losetup -f); mknod -m660 "$bdev" b 7 "${bdev##*loop}" 2>/dev/null || true
  losetup "$bdev" /var/tmp/kiwi-live.ext4
  mount "$bdev" "$build"

  # kpartx mapper (no udev -> default partx leaves no loop part nodes).
  mkdir -p /etc
  printf "mapper:\n  part_mapper: kpartx\n" > /etc/kiwi.yml

  kiwi-ng --logfile stdout --type="$IMAGE_TYPE" --profile="$PROFILE" \
       --kiwi-file=Fedora.kiwi \
       system build --description . --target-dir "$build"

  # Add the dedicated FORENSIC (zero-write) boot entry to the live ISO grub menu
  # (clones the default entry + crosscut.forensic rd.live.overlay.readonly) [F24].
  for _iso in "$build"/*.iso; do [ -e "$_iso" ] && bash /src/image/add-forensic-bootentry.sh "$_iso"; done

  dest=/src/out/liveiso/$ARCH
  mkdir -p "$dest"
  find "$build" -maxdepth 1 -type f \
       \( -name "*.iso" -o -name "*.packages" -o -name "*.verified" \
          -o -name "*.log" -o -name "*.sha256" \) \
       -exec cp -v {} "$dest/" \;
  ls -lh "$dest"
'

echo ">> artifacts in $TARGET:"
ls -lh "$TARGET" | grep -vE '^total' || true
