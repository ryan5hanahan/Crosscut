#!/usr/bin/env bash
# Build a *crosscut* aarch64 Xfce disk appliance (qcow2/raw) with kiwi that
# ships a SELinux-LABELED rootfs, bootable **enforcing** (no selinux=0).
#
# This is build-crosscut-appliance.sh WITHOUT the two no-SELinux shims. The
# reason the sibling script needs them is the default podman machine (libkrun)
# whose kernel has NO SELinux and NO udev; kiwi's build-time `setfiles` relabel
# then fails and `rsync --xattrs` dies on security.selinux, so that script
# no-ops setfiles, drops --xattrs and ships an UNLABELED rootfs that must boot
# selinux=0 (see image/NOTES.md #6/#8 and image/NOTES-crosscut.md caveat #1).
#
# A podman machine on **Apple Virtualization** runs a full Fedora kernel WITH
# SELinux + udev, so both shims come off:
#   * kiwi's real `setfiles` relabel runs  -> rootfs ships LABELED;
#   * real `rsync --xattrs` copies security.selinux during the root sync;
#   * no `/.autorelabel` is forced (labels are already correct).
# Everything else from the proven flow is kept (see "WHY KEPT" below).
#
# Target builder: the applehv machine's ROOTFUL connection, addressed EXPLICITLY
# with `podman -c <conn>` so the running libkrun default machine is never
# touched. Default connection name below; override with PODMAN_CONNECTION.
#
#   podman machine init --provider applehv --rootful --cpus 8 --memory 12288 \
#          --disk-size 120 crosscut-selinux
#   podman machine start crosscut-selinux        # libkrun default must be stopped;
#                                                # podman runs only ONE VM at a time.
#   podman -c crosscut-selinux-root build -t crosscut-builder:45-aarch64 \
#          -f build/Containerfile build/
#   image/build-crosscut-appliance-selinux.sh
#
# Env overrides: ARCH, RELEASEVER, BRANCH, PROFILE, IMAGE_TYPE, BUILDER_IMAGE,
#                CONTAINER_ENGINE, PODMAN_CONNECTION, REPO_PATH, OUT_SUFFIX.
set -euo pipefail

ARCH="${ARCH:-$(uname -m | sed 's/^arm64$/aarch64/')}"
RELEASEVER="${RELEASEVER:-45}"
BRANCH="${BRANCH:-f44}"            # only f40..f44+rawhide exist; we patch ->45
PROFILE="${PROFILE:-Xfce-Disk}"   # -> Xfce-Desktop + BootDiskCore (oem disk)
IMAGE_TYPE="${IMAGE_TYPE:-oem}"
ENGINE="${CONTAINER_ENGINE:-podman}"
CONNECTION="${PODMAN_CONNECTION:-crosscut-selinux-root}"   # applehv SELinux+udev builder
BUILDER_IMAGE="${BUILDER_IMAGE:-crosscut-builder:${RELEASEVER}-${ARCH}}"
REPO_PATH="${REPO_PATH:-file:///src/out/repo/${ARCH}}"   # local repo, in-container
OUT_SUFFIX="${OUT_SUFFIX:-crosscut-selinux}"

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DESC="$ROOT/out/kiwi-work/fkd"                        # upstream descriptions (gitignored)
TARGET="$ROOT/out/appliance/${ARCH}-${OUT_SUFFIX}"   # kiwi output (gitignored)
mkdir -p "$ROOT/out/kiwi-work" "$TARGET"

# Address the applehv builder EXPLICITLY; never disturb the libkrun default.
ENGINE_CMD=($ENGINE)
if [ "$ENGINE" = podman ] && [ -n "$CONNECTION" ]; then
  ENGINE_CMD+=(-c "$CONNECTION")
fi
echo ">> engine: ${ENGINE_CMD[*]}"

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
DESC_REV="$(git -C "$DESC" rev-parse --short HEAD)"
echo ">> descriptions: branch=$BRANCH rev=$DESC_REV arch=$ARCH releasever=$RELEASEVER (patched)"

# 1b. crosscut integration — patch the fresh descriptions (idempotent via the
#     git reset above). Done on the host; the files are bind-mounted into /src.
#     IDENTICAL to build-crosscut-appliance.sh (local repo + 5 config + 18 tools
#     + release swap + onlyRequired).
CROSSCUT_CONFIG_PKGS="crosscut-release crosscut-repos crosscut-defaults crosscut-menu crosscut-extras"
CROSSCUT_TOOL_PKGS="amass naabu chisel bettercap exploitdb crunch netdiscover dirb nikto sqlmap commix recon-ng spiderfoot theharvester hashid volatility3 wifite responder"

CC_REPO_PATH="$REPO_PATH" \
CC_RELEASEVER="$RELEASEVER" \
CC_PROFILE="$PROFILE" \
CC_PKGS="$CROSSCUT_CONFIG_PKGS $CROSSCUT_TOOL_PKGS" \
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

# crosscut posture bake (NOT a SELinux shim). Unlike build-crosscut-appliance.sh
# we do NOT no-op setfiles and do NOT touch /.autorelabel: this builder has a
# SELinux kernel, so kiwi's build-time `setfiles` relabel runs for real and the
# rootfs ships LABELED, bootable enforcing. Only the crosscut posture preset is
# baked here, for the same reason as the sibling script: at firstboot the rootfs
# is read-only and `preset-all` fails ("Read-only file system"), which would
# leave desktop/network daemons listening. Running it now bakes the crosscut
# 85-preset disables into the image so no non-loopback listeners come up [S1-S3].
if ! grep -q "crosscut-selinux-posture" "$DESC/config.sh"; then
  grep -v '^exit 0$' "$DESC/config.sh" > "$DESC/config.sh.new"
  cat >> "$DESC/config.sh.new" <<'POSTURE'

# crosscut-selinux-posture (keep kiwi's real setfiles relabel; no /.autorelabel)
systemctl preset-all --preset-mode=enable-disable 2>/dev/null || true
exit 0
POSTURE
  mv "$DESC/config.sh.new" "$DESC/config.sh"
fi

VOLZ=":z"; [ "$ENGINE" = podman ] || VOLZ=""

# 2. Build inside the builder. SELinux shims (rsync --xattrs drop, setfiles
#    no-op) are GONE. The remaining helpers are KEPT and here is WHY KEPT:
#    - loop /dev nodes: guarded `[ -e ] ||`, so udev-populated nodes make them
#      no-ops on this builder; harmless if present, safety-net if not.
#    - ext4-on-loop build area: REQUIRED. The /src bind mount is virtiofs, which
#      cannot store the security.selinux xattrs kiwi now writes; a real ext4
#      block device gives an xattr-capable build fs (also fixes grub2-editenv
#      overlay canonicalisation, NOTES.md #5/#7). More important with SELinux on.
#    - kpartx part_mapper: a documented kiwi runtime option (NOTES.md #9), not a
#      hack; harmless with udev and keeps /dev/mapper/loopNpM deterministic.
#    - /dev/mapper/loopN symlink: for editbootinstall_rpilegacy.sh (NOTES.md #10).
mkdir -p "$ROOT/out/kiwi-cache"   # persist kiwi's shared RPM cache across runs
"${ENGINE_CMD[@]}" run --rm --privileged -v "$ROOT:/src$VOLZ" \
  -v "$ROOT/out/kiwi-cache:/var/cache/kiwi$VOLZ" -w /src "$BUILDER_IMAGE" bash -euo pipefail -c '
  # Loop nodes (no-op when udev already created them).
  losetup -f >/dev/null 2>&1 || true
  for i in $(seq 0 15); do [ -e /dev/loop$i ] || mknod -m660 /dev/loop$i b 7 "$i"; done
  mkdir -p /dev/mapper
  for i in $(seq 0 15); do [ -e /dev/mapper/loop$i ] || ln -s /dev/loop$i /dev/mapper/loop$i; done

  # Back the build area with a real xattr-capable block device (ext4 on loop):
  # the /src bind mount is virtiofs (no xattrs) and overlayfs breaks
  # grub2-editenv canonicalisation. Required for SELinux labels on the rootfs.
  build=/var/tmp/kiwi-appliance
  umount "$build" 2>/dev/null || true
  rm -rf "$build" /var/tmp/kiwi-build.ext4; mkdir -p "$build"
  truncate -s 40G /var/tmp/kiwi-build.ext4
  mkfs.ext4 -q /var/tmp/kiwi-build.ext4
  bdev=$(losetup -f); mknod -m660 "$bdev" b 7 "${bdev##*loop}" 2>/dev/null || true
  losetup "$bdev" /var/tmp/kiwi-build.ext4
  mount "$bdev" "$build"

  # kpartx mapper (documented kiwi option; deterministic /dev/mapper/loopNpM).
  mkdir -p /etc
  printf "mapper:\n  part_mapper: kpartx\n" > /etc/kiwi.yml

  # Stage the kiwi description onto the seclabel ext4. REQUIRED on an enforcing
  # SELinux host: kiwi copies its root/ overlay into the image tree with
  # `rsync -X`; the /src bind mount is virtiofs and exposes NO security.selinux,
  # so for files present in both, rsync tries to removexattr security.selinux on
  # the labeled ext4 dest -> fails ("fremovexattr security.selinux: Permission
  # denied") because removing a SELinux label is EPERM on a seclabel fs (true
  # even for unconfined_t root). Copying the description onto the ext4 first
  # gives the overlay source real labels, so rsync only setxattr. [applehv fix]
  desc="$build/desc"; target="$build/target"
  mkdir -p "$desc" "$target"
  cp -a /src/out/kiwi-work/fkd/. "$desc/"
  cd "$desc"
  kiwi-ng --logfile stdout --type='"$IMAGE_TYPE"' --profile='"$PROFILE"' \
       --kiwi-file=Fedora.kiwi \
       system build --description . --target-dir "$target"

  # Copy out the image + manifests + log (not the multi-GB unpacked root tree).
  dest=/src/out/appliance/'"$ARCH"'-'"$OUT_SUFFIX"'
  mkdir -p "$dest"
  find "$target" -maxdepth 1 -type f \
       \( -name "*.raw" -o -name "*.qcow2" -o -name "*.vmdk" -o -name "*.xz" \
          -o -name "*.packages" -o -name "*.verified" -o -name "*.log" \) \
       -exec cp -v {} "$dest/" \;
  ls -lh "$dest"
'

echo ">> artifacts in $TARGET:"
ls -lh "$TARGET" | grep -vE '^total|build/' || true
