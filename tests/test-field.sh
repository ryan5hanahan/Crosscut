#!/bin/bash
# TG.6 / F24 forensic zero-write check. Boots the crosscut live ISO in FORENSIC mode
# (crosscut.forensic) in qemu with a scratch "evidence" disk attached, then verifies
# the evidence bytes are UNCHANGED across the run — i.e. the forensic mode made zero
# writes to attached media (no automount, no swap, no journal replay; blockdev --setro).
#
# Runs on the x86_64 build host (qemu-system-x86_64). Pass the ISO; it extracts the
# kernel/initrd and the live boot args from the ISO itself and direct-boots them with
# crosscut.forensic appended (so it works without a dedicated grub entry / interaction).
#
# PASS: evidence sha256 identical before and after. FAIL: any byte changed.
set -euo pipefail
ISO=${1:?usage: test-field.sh <live.iso>}
BOOT_SECS=${BOOT_SECS:-240}
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT

echo ">> extracting kernel/initrd + live args from $ISO"
mkdir -p "$W/iso"
# bsdtar reads ISO9660; fall back to 7z.
bsdtar -C "$W/iso" -xf "$ISO" 2>/dev/null || 7z x -o"$W/iso" "$ISO" >/dev/null
K=$(find "$W/iso" -type f \( -name 'vmlinuz*' -o -name 'linux' \) | head -1)
I=$(find "$W/iso" -type f \( -name 'initrd*.img' -o -name 'init*.img' -o -name 'initrd' \) | head -1)
GCFG=$(find "$W/iso" -name grub.cfg | head -1)
[ -n "$K" ] && [ -n "$I" ] && [ -n "$GCFG" ] || { echo "!! could not find kernel/initrd/grub.cfg in ISO" >&2; exit 2; }
# grab the first linux line's args (root=live:... rd.live.* etc.), minus the kernel path
LIVE_ARGS=$(grep -m1 -E '^\s*linux(efi)?\s' "$GCFG" | sed -E 's|^\s*linux(efi)?\s+\S+\s*||')
echo ">> live args: $LIVE_ARGS"
LABEL=$(blkid -o value -s LABEL "$ISO" 2>/dev/null || true)

echo ">> making scratch evidence disk (clean ext4 — forensic must not even touch it)"
EV="$W/evidence.raw"; truncate -s 256M "$EV"; mkfs.ext4 -q -L EVIDENCE "$EV"
BEFORE=$(sha256sum "$EV" | awk '{print $1}')
echo ">> evidence sha256 before: $BEFORE"

echo ">> booting FORENSIC in qemu for ${BOOT_SECS}s (headless), evidence disk attached"
timeout "${BOOT_SECS}s" qemu-system-x86_64 \
  -machine q35 -m 2048 -smp 2 -no-reboot \
  -kernel "$K" -initrd "$I" \
  -append "${LIVE_ARGS} crosscut.forensic console=ttyS0 systemd.unit=multi-user.target" \
  -drive file="$ISO",media=cdrom,readonly=on \
  -drive file="$EV",format=raw,if=virtio \
  -nographic -serial file:"$W/serial.log" >/dev/null 2>&1 || true

AFTER=$(sha256sum "$EV" | awk '{print $1}')
echo ">> evidence sha256 after:  $AFTER"
echo ">> forensic service ran?"; grep -i "crosscut-forensic" "$W/serial.log" 2>/dev/null | tail -3 || echo "   (no forensic marker in serial — check boot)"
if [ "$BEFORE" = "$AFTER" ]; then
  echo "PASS: zero writes to the evidence disk in forensic mode."
else
  echo "FAIL: evidence disk changed — forensic mode wrote to attached media!"; exit 1
fi
