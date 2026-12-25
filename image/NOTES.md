# T0.3 — kiwi aarch64 disk-appliance feasibility (spike)

Goal (SPEC §3, §3.2): prove we can build a Fedora **aarch64 Xfce disk
appliance** (qcow2/raw — the aarch64 primary deliverable, since the aarch64
Xfce *live ISO* hits the ~2 GB ceiling) with kiwi from Fedora's upstream
`fedora-kiwi-descriptions`, outside Koji, and that it boots under UEFI.

## Verdict

**kiwi WORKS for aarch64 disk appliances. Use kiwi — the `livemedia-creator`
fallback is NOT needed.** A full Fedora Xfce aarch64 `oem` disk image built
from the unmodified upstream `Xfce-Disk` profile and booted to a login prompt
under UEFI (edk2/AAVMF) on `qemu-system-aarch64 + HVF`. Every problem hit was
an *environment* limitation of the Apple-Silicon podman/libkrun machine (no
SELinux, no udev, rootless), never a kiwi or profile limitation — a stock
SELinux+udev Fedora builder (bare metal, or an applehv/qemu podman machine, or
Koji) would need none of the shims below.

## What was built

- Tool: `kiwi-ng` 11.1.31 (python3-kiwi + kiwi-cli) in `crosscut-builder:45-aarch64`
  (Fedora 45 builder, aarch64 native; base digest
  `sha256:2319c887162e5344834885bd0e51549f6c9087fdb0fcc6295a18e3b306340a07`).
- Descriptions: https://pagure.io/fedora-kiwi-descriptions, branch **`f44`** (rev `dfc49a5`).
- Profile `Xfce-Disk` → resolves to `Xfce-Desktop, DesktopCommon, BaseCommon,
  HardwareCommon, BootDiskCore, BootCore`; build type `oem` (disk image).
  1878 packages (`Fedora.aarch64-44.packages`).
- aarch64 `BootDiskCore` type (`components/boot.xml`): `image="oem"`,
  `firmware="uefi"`, btrfs root (subvols root/home/var, zstd:1), separate ext4
  `/boot` (2000 MB) + 500 MB ESP, `grub2` BLS, `shim-signed-aa64` + `grub2-efi-aa64`.
  `force_mbr`/`disk_start_sector=34816`/`editbootinstall_rpilegacy.sh` are
  Raspberry-Pi legacy-boot carry-overs; they are harmless under QEMU UEFI.

### Release version: F44, not the pinned F45

Upstream has **no f45 branch** (f40..f44 + rawhide only). The `f44` branch pins
`<release-version>44</release-version>` in `Fedora.kiwi`, so it composes a
genuine **Fedora 44** image regardless of the F45 builder (confirmed: guest
kernel `7.3.10-200.fc44.aarch64`, `Fedora Linux 44 (Xfce)`). The project pin is
`RELEASEVER=45` (T0.5). Path to a true F45 image, for TF.1: upstream ships an
f45 branch, **or** patch `release-version`/`version` to 45 and re-verify the f44
package list against F45 (44→45 drift is small). F44 is valid evidence that the
kiwi mechanism works for aarch64. `BRANCH=rawhide image/build-appliance.sh`
builds the current rawhide release instead.

## Exact build command

```sh
# Host (Apple Silicon). podman machine MUST be rootful (see blocker #1).
image/build-appliance.sh
#   defaults: ARCH=aarch64 RELEASEVER=45 BRANCH=f44 PROFILE=Xfce-Disk IMAGE_TYPE=oem
```

which runs, inside the privileged builder (after the shims):

```sh
kiwi-ng --logfile stdout --type=oem --profile=Xfce-Disk --kiwi-file=Fedora.kiwi \
        system build --description . --target-dir /var/tmp/kiwi-appliance
```

Build time ~12 min with a warm RPM cache (`out/kiwi-cache`, persisted across
runs); the first run is network-bound (mirror pull of ~3.5 GB).

## Image

- Output dir: `out/appliance/aarch64/` (gitignored).
- `Fedora.aarch64-44.raw` — **14,119,075,840 bytes apparent (14.1 GB), ~11 GB
  allocated (sparse)**. Partition table MBR (GPT→MBR via `force_mbr`): p1 ESP
  FAT16 (type 0x06, RPi-legacy id set by `editbootinstall_rpilegacy.sh`), p2
  ext4 `/boot` 2 GB, p3 btrfs root ~10.7 GB (`oem-resize=false`, grows on first
  boot via `x-systemd.growfs`).
- This is well above the ~2 GB aarch64 Xfce **live-ISO** ceiling (BZ #2352682,
  #2360057) — which is exactly why §3.2 makes the **disk appliance** the aarch64
  primary. A disk image has no such ceiling.
- Also emitted: `.packages` (manifest), `.verified` (kiwi rpm -V report),
  `boot-serial-full.log` + `boot-serial-evidence.txt` (boot capture, below).

## Boot evidence — qemu-system-aarch64 + HVF, UEFI, headless serial

Firmware: brew `edk2-aarch64-code.fd` (64 MiB AAVMF) + a writable copy of
`edk2-aarch64-vars.fd`. Command (see `boot-qemu.sh` in the spike scratch):

```sh
qemu-system-aarch64 -machine virt,gic-version=3 -accel hvf -cpu host -smp 4 -m 4096 \
  -drive if=pflash,format=raw,readonly=on,file=edk2-aarch64-code.fd \
  -drive if=pflash,format=raw,file=<writable vars copy> \
  -drive if=none,file=Fedora.aarch64-44.raw,format=raw,id=hd0 \
  -device virtio-blk-pci,drive=hd0,bootindex=0 \
  -nographic -serial file:serial.log -monitor none -no-reboot
```

Before booting, the BLS entry (`/boot/loader/entries/*.conf`, on p2) got
`console=ttyAMA0,115200 enforcing=0 selinux=0` appended so the headless serial
shows the boot and a getty; `/.autorelabel` was removed (labels irrelevant with
`selinux=0`). Serial markers observed (de-ANSI'd), in order:

```
BdsDxe: loading Boot0002 "UEFI Misc Device" from PciRoot(0x0)/Pci(0x1,0x0)
BdsDxe: starting Boot0002 "UEFI Misc Device" ...
[  OK  ] Reached target initrd-switch-root.target - Switch Root.
... systemd[1] ... hostname=fedora ...
[  OK  ] Reached target basic.target - Basic System.
[  OK  ] Reached target network-online.target - Network is Online.
[  OK  ] Started session-1.scope - Session 1 of User root.
(serial-getty@ttyAMA0.service, agetty pid 1037)
Fedora Linux 44 (Xfce)
Kernel 7.3.10-200.fc44.aarch64 on aarch64 (ttyAMA0)
fedora login:
```

That is: **edk2/AAVMF UEFI firmware → shim/grub2 from the ESP → kernel
7.3.10-200.fc44.aarch64 → systemd → multi-user userspace → serial-getty login
prompt.** Boot to userspace under UEFI is confirmed. Full-graphical-Xfce
confirmation is the owner's manual UTM step (SPEC T0.3).

**Secure Boot: NOT active in this test** — booted with the plain (non-SB) AAVMF
`edk2-aarch64-code.fd`, so SB was not enforced. The image *does* contain
`shim-signed-aa64` + signed `grub2-efi-aa64` + `BOOTAA64.CSV`, so SB is
achievable under UTM's QEMU backend with SB-enabled firmware + enrolled keys
(Apple Virtualization has no SB/TPM) — that's the owner's manual step, out of
scope for this spike.

## Blockers hit and fixes (all environmental — the Apple-Silicon podman machine)

The Mac's `podman machine` is a rootless libkrun micro-VM whose kernel has **no
SELinux and no udev**. kiwi assumes a normal Fedora build host. Each fix is in
`build-appliance.sh`; the root cause is the same VM, not kiwi.

1. **Loop devices unavailable (rootless machine).** `losetup -f` → `Permission
   denied`, no `loop` block driver in `/proc/devices`, `mknod` EPERM even with
   `--privileged`. **Fix (one-time, manual):** make the machine rootful —
   `podman machine stop && podman machine set --rootful && podman machine start`.
   Rootful has a **separate image store**, so the builder was rebuilt once
   (`make builder`). *This is a prerequisite, noted in the script header.*
2. **Loop `/dev` nodes not auto-created** (no udev): the kernel allocates loop
   devices but `/dev/loopN` never appears. **Fix:** pre-`mknod /dev/loop0..15`.
3. **pagure serves dumb HTTP** → `git clone --depth 1` fails. **Fix:** full clone.
4. **kiwi 11.1.31 lacks `--color-output`** (used by upstream `kiwi-build`
   wrapper). **Fix:** call `kiwi-ng` directly.
5. **Bind-mount target-dir lacks xattrs/ACLs** (virtiofs/fuse) → kiwi aborts.
   **Fix:** build in the container fs on an **ext4 image on a loop device**
   (also needed for #7), copy the result out to `out/`.
6. **No SELinux kernel → `rsync --xattrs` dies** on `security.selinux` during
   the root sync. **Fix:** shadow `rsync` with a wrapper that drops `--xattrs`
   (cost: no SELinux file labels / file-caps in the image; relabel on first
   boot or boot `selinux=0`).
7. **`grub2-editenv` can't canonicalise overlayfs** ("failed to get canonical
   path of overlay") in `config.sh`. **Fix:** the ext4-on-loop build area (#5)
   gives a real block device.
8. **No SELinux kernel → kiwi's `setfiles` relabel fails** ("Invalid
   argument"). **Fix:** append an in-chroot shim to `config.sh` that replaces
   `setfiles` with a no-op and touches `/.autorelabel` (defer labeling to the
   guest, which has SELinux).
9. **No udev → default `partx` mapper leaves no `/dev/loopNpM`** → "Device
   /dev/loop4p1 does not exist". **Fix:** set kiwi's **`part_mapper: kpartx`**
   (supported runtime-config in `/etc/kiwi.yml`); device-mapper makes usable
   `/dev/mapper/loopNpM` without udev. *(Not a hack — a documented kiwi option.)*
10. **`editbootinstall_rpilegacy.sh` assumed partx naming** → with kpartx it
    looked for `/dev/mapper/loopN` (whole disk). **Fix:** symlink
    `/dev/mapper/loopN → /dev/loopN` so its `sfdisk --change-id` finds the disk.

Takeaway for TF.1: on a proper SELinux+udev builder, only #3 (full clone) and #4
(no `--color-output`) remain; #1,#2,#5–#10 all disappear. The shims are guarded
and idempotent, so the script is safe to keep as-is for this Mac.

## Fallback decision: kiwi vs livemedia-creator

**kiwi.** It drove the complete upstream `Xfce-Disk` pipeline outside Koji and
produced a UEFI-bootable aarch64 appliance. No reason to invoke the kickstart /
`livemedia-creator` fallback. The SPEC §3 assumption ("Xfce profile current and
buildable outside Koji") holds for the disk appliance on the f44 branch.

## x86_64 parity (T0.3, built + UEFI-booted on the x86_64 build host)

**Same verdict: kiwi WORKS.** The unmodified `image/build-appliance.sh`
(`ARCH=x86_64 RELEASEVER=45 BRANCH=f44 CONTAINER_ENGINE=docker`) composed a
Fedora **44** x86_64 Xfce `oem` disk image on the x86_64 build host (Intel, colima/docker)
and UEFI-booted it to a login prompt. Script sha256 unchanged — **no x86_64
edit needed**; the parametric flow and all shims carried over.

- Image: `out/appliance/x86_64/Fedora.x86_64-44.raw`, **12.94 GB**, GPT,
  **hybrid BIOS+UEFI**: BIOS-boot(2M) + ESP(500M) + ext4 `/boot`(2G) + btrfs
  root(9.6G, `subvol=root`). Kernel `7.3.10-200.fc44.x86_64`, `fedora-release-xfce 44`.
- Boot chain OBSERVED on serial (`out/appliance/x86_64/boot-serial-{evidence.txt,full.log}`):
  edk2/OVMF `BdsDxe` → `GRUB 2.12` → `Linux 7.3.10-200.fc44.x86_64` → systemd
  `multi-user.target` → `serial-getty@ttyS0` → `fedora login:` (~150 s).
- Shims: SELinux `setfiles` + `rsync --xattrs` shims were REQUIRED (same as
  aarch64; image ships unlabeled, boots `selinux=0`). The `editbootinstall_rpilegacy`
  loop→mapper symlink shim was redundant on x86 (aarch64-only hook) but harmless.

### Caveats for the real boot-matrix test (TG.2)
- **Accelerator:** boot ran under **TCG software emulation**, not HVF/KVM —
  `brew install qemu` is unsupported on the x86_64 build host (Tier-3 Intel + macOS 26; source
  build fails on glib `intl`), and the colima container has no `/dev/kvm`. Proof
  is valid (firmware→login chain is accel-independent); TG.2 should re-run with
  real acceleration for performance + stability.
- **BIOS path untested:** the image is BIOS+UEFI hybrid; only the UEFI path was
  booted here. TG.2 must also boot the SeaBIOS/BIOS-boot path (F3: x86_64 boots
  under BIOS *and* UEFI).
- Boot-test harness left on the x86_64 build host as docker image `crosscut-bootspike:x86`
  (builder + qemu-system-x86_64 11.1.3 + edk2-ovmf + kpartx). Reusable for TG.2;
  `docker rmi crosscut-bootspike:x86` to reclaim ~2 GB.
