#!/bin/bash
# Add a dedicated FORENSIC boot entry to a crosscut live ISO's grub menu: clone the
# default entry and append `crosscut.forensic rd.live.overlay.readonly` so selecting
# it boots the zero-write forensic mode (crosscut-forensic.service blocks disk writes).
# Remasters the ISO preserving its boot image (needs xorriso — run in the builder).
# Usage: add-forensic-bootentry.sh <iso> [out-iso]   (out defaults to <iso>)
set -euo pipefail
ISO=${1:?usage: add-forensic-bootentry.sh <iso> [out-iso]}
OUT=${2:-$ISO}
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
GP=boot/grub2/grub.cfg

xorriso -osirrox on -indev "$ISO" -extract "/$GP" "$W/grub.cfg" >/dev/null 2>&1
grep -q 'crosscut.forensic' "$W/grub.cfg" && { echo "forensic entry already present"; [ "$OUT" != "$ISO" ] && cp "$ISO" "$OUT"; exit 0; }

# default entry's linux/initrd lines (first menuentry)
LINUX=$(awk '/^menuentry /{n++} n==1 && /^[[:space:]]*linux/{sub(/^[[:space:]]+/,"");print;exit}' "$W/grub.cfg")
INITRD=$(awk '/^menuentry /{n++} n==1 && /^[[:space:]]*initrd/{sub(/^[[:space:]]+/,"");print;exit}' "$W/grub.cfg")
[ -n "$LINUX" ] && [ -n "$INITRD" ] || { echo "!! could not find default linux/initrd lines" >&2; exit 2; }

# write a forensic menuentry right after the first menuentry block, cloning linux+forensic flags
awk -v lx="$LINUX crosscut.forensic rd.live.overlay.readonly" -v ir="$INITRD" '
  { print }
  /^menuentry /{ blk++ }
  blk==1 && /^}/ && !done {
    print ""
    print "menuentry \"crosscut FORENSIC (read-only, no disk writes)\" --class fedora --class gnu-linux --class gnu --class os {"
    print "\t" lx
    print "\t" ir
    print "}"
    done=1
  }
' "$W/grub.cfg" > "$W/grub.cfg.new"

echo ">> forensic entry:"; grep -n 'crosscut.forensic' "$W/grub.cfg.new"
TMP="${OUT}.tmp.$$"
xorriso -indev "$ISO" -outdev "$TMP" \
        -boot_image any replay \
        -overwrite on \
        -map "$W/grub.cfg.new" "/$GP" \
        -commit
mv -f "$TMP" "$OUT"
# verify
xorriso -osirrox on -indev "$OUT" -extract "/$GP" "$W/check.cfg" >/dev/null 2>&1
grep -q 'crosscut.forensic' "$W/check.cfg" && echo ">> OK: forensic entry present in $OUT" || { echo "!! forensic entry missing in output" >&2; exit 3; }
