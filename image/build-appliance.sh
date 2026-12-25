#!/usr/bin/env bash
# Build a Fedora aarch64 Xfce *disk appliance* (qcow2/raw) with kiwi, inside the
# crosscut builder container. Primary aarch64 deliverable per SPEC §3.2 (the
# aarch64 live ISO has the ~2 GB ceiling problem — disk image is first-class).
# Spike deliverable for T0.3.
#
# Usage:  image/build-appliance.sh
# Env overrides: ARCH, RELEASEVER, BRANCH, PROFILE, IMAGE_TYPE, BUILDER_IMAGE,
#                CONTAINER_ENGINE.
#
# Requirements on the host:
#   * podman machine must be ROOTFUL  (`podman machine set --rootful`).
#     kiwi needs loop devices; the libkrun/applehv machine only exposes them to
#     rootful containers, and even then the /dev loop nodes are not
#     auto-created — the in-container shim below pre-creates them. [see NOTES.md]
set -euo pipefail

ARCH="${ARCH:-$(uname -m | sed 's/^arm64$/aarch64/')}"
RELEASEVER="${RELEASEVER:-45}"
# Upstream fedora-kiwi-descriptions has NO f45 branch (f40..f44 + rawhide). The
# f44 branch pins <release-version>44</release-version> in Fedora.kiwi, so it
# composes a genuine Fedora 44 image regardless of the builder's own release.
# (rawhide composes the current rawhide release.) For a true F45 image an f45
# branch would be needed upstream, or release-version patched to 45 — see NOTES.
BRANCH="${BRANCH:-f44}"
PROFILE="${PROFILE:-Xfce-Disk}"   # -> Xfce-Desktop + BootDiskCore (oem disk)
IMAGE_TYPE="${IMAGE_TYPE:-oem}"
ENGINE="${CONTAINER_ENGINE:-podman}"
BUILDER_IMAGE="${BUILDER_IMAGE:-crosscut-builder:${RELEASEVER}-${ARCH}}"

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DESC="$ROOT/out/kiwi-work/fkd"               # upstream descriptions (gitignored)
TARGET="$ROOT/out/appliance/${ARCH}"         # kiwi output (gitignored)
mkdir -p "$ROOT/out/kiwi-work" "$TARGET"

# 1. Fetch/refresh the upstream kiwi descriptions at the chosen branch.
#    pagure.io serves dumb HTTP — no shallow clone (--depth), so clone in full.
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
echo ">> descriptions: branch=$BRANCH rev=$DESC_REV  arch=$ARCH releasever(dnf)=auto"

# ponytail: no-SELinux-kernel shim. Ceiling: the build VM kernel has no SELinux,
# so kiwi's build-time `setfiles` relabel fails ("Invalid argument" writing
# security.selinux). Neutralise it in-chroot and defer labeling to first boot
# (the *guest* kernel has SELinux), which is how cloud images relabel anyway.
# Idempotent: the git reset above restores config.sh, then we re-append.
# Upgrade path: build on an SELinux-enabled machine and drop this block.
if ! grep -q "crosscut-spike-selinux-shim" "$DESC/config.sh"; then
  # config.sh ends in a lone `exit 0`; drop it so the shim runs, then re-add it.
  grep -v '^exit 0$' "$DESC/config.sh" > "$DESC/config.sh.new"
  cat >> "$DESC/config.sh.new" <<'SHIM'

# crosscut-spike-selinux-shim
sfp="$(command -v setfiles 2>/dev/null || echo /usr/sbin/setfiles)"
printf '#!/bin/sh\nexit 0\n' > "$sfp" && chmod +x "$sfp"
: > /.autorelabel
exit 0
SHIM
  mv "$DESC/config.sh.new" "$DESC/config.sh"
fi

VOLZ=":z"; [ "$ENGINE" = podman ] || VOLZ=""

# 2. Build inside the builder. --privileged for loop devices; the shim recovers
#    the loop /dev nodes that the podman machine kernel allocates but does not
#    materialise (see header). kiwi grabs them with `losetup -f`.
# kiwi needs a target-dir with xattrs/ACLs. The /src bind mount is virtiofs/fuse
# (no xattrs), so build on the container's own fs (/var/tmp) and copy the image
# artifacts out to the bind-mounted out/ afterwards.
mkdir -p "$ROOT/out/kiwi-cache"   # persist kiwi's shared RPM cache across runs
$ENGINE run --rm --privileged -v "$ROOT:/src$VOLZ" \
  -v "$ROOT/out/kiwi-cache:/var/cache/kiwi$VOLZ" -w /src "$BUILDER_IMAGE" bash -euo pipefail -c '
  # Pre-create loop nodes so kiwi/losetup find them (machine /dev is not udev-populated).
  losetup -f >/dev/null 2>&1 || true
  for i in $(seq 0 15); do [ -e /dev/loop$i ] || mknod -m660 /dev/loop$i b 7 "$i"; done
  [ -e /dev/mapper/control ] || dmsetup version >/dev/null 2>&1 || true
  # With the kpartx mapper, partitions are /dev/mapper/loopNpM but the WHOLE-disk
  # device stays /dev/loopN. Fedoras aarch64 editbootinstall_rpilegacy.sh strips
  # the "pM" to get the disk and so looks for /dev/mapper/loopN (partx naming).
  # Symlink it to the real /dev/loopN so that hook (sfdisk --change-id) works.
  mkdir -p /dev/mapper
  for i in $(seq 0 15); do [ -e /dev/mapper/loop$i ] || ln -s /dev/loop$i /dev/mapper/loop$i; done

  # ponytail: rsync-xattr shim — real ceiling is the machine kernel has NO
  # SELinux, so the security.* xattr namespace is unwritable and kiwis internal
  # `rsync --xattrs` dies on security.selinux. We drop --xattrs so kiwi can
  # compose the image; cost: the rootfs ships without SELinux file labels (and
  # file capabilities), so boot it with enforcing=0 or let first-boot relabel.
  # Upgrade path: build on an SELinux-enabled machine (applehv/qemu) and remove.
  cat > /usr/local/bin/rsync <<"RSYNC"
#!/bin/bash
args=(); for a in "$@"; do case "$a" in --xattrs|-X) ;; *) args+=("$a");; esac; done
exec /usr/bin/rsync "${args[@]}"
RSYNC
  chmod +x /usr/local/bin/rsync

  # kiwi builds the image-root under target-dir. config.sh runs grub2-editenv,
  # which canonicalises the backing device of /boot/grub2/grubenv and FAILS on
  # the container overlayfs ("failed to get canonical path of overlay"). So back
  # the build area with a real block device: an ext4 image on a loop device.
  build=/var/tmp/kiwi-appliance
  umount "$build" 2>/dev/null || true
  rm -rf "$build" /var/tmp/kiwi-build.ext4; mkdir -p "$build"
  truncate -s 40G /var/tmp/kiwi-build.ext4
  mkfs.ext4 -q /var/tmp/kiwi-build.ext4
  bdev=$(losetup -f); mknod -m660 "$bdev" b 7 "${bdev##*loop}" 2>/dev/null || true
  losetup "$bdev" /var/tmp/kiwi-build.ext4
  mount "$bdev" "$build"

  # No udev here, so kiwis default partition mapper (partx) leaves no
  # /dev/loopNpM nodes and kiwi aborts ("Device /dev/loop4p1 does not exist").
  # Switch kiwi to the kpartx mapper (a supported runtime-config setting, not a
  # hack): device-mapper creates usable /dev/mapper/loopNpM nodes without udev.
  mkdir -p /etc
  printf "mapper:\n  part_mapper: kpartx\n" > /etc/kiwi.yml

  cd /src/out/kiwi-work/fkd
  kiwi-ng --logfile stdout --type='"$IMAGE_TYPE"' --profile='"$PROFILE"' \
       --kiwi-file=Fedora.kiwi \
       system build --description . --target-dir "$build"

  # Copy out the image + manifests + log (not the multi-GB unpacked root tree).
  dest=/src/out/appliance/'"$ARCH"'
  mkdir -p "$dest"
  find "$build" -maxdepth 1 -type f \
       \( -name "*.raw" -o -name "*.qcow2" -o -name "*.vmdk" -o -name "*.xz" \
          -o -name "*.packages" -o -name "*.verified" -o -name "*.log" \) \
       -exec cp -v {} "$dest/" \;
  ls -lh "$dest"
'

echo ">> artifacts in $TARGET:"
ls -lh "$TARGET" | grep -vE '^total|build/' || true
