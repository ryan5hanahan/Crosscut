# crosscut bootable image (TF) — build + boot evidence

`image/build-crosscut-appliance.sh` composes a bootable aarch64 crosscut disk
appliance on the proven T0.3 kiwi flow, then we boot-test it under qemu/HVF.

## What it does
- Builds Fedora's upstream `Xfce-Disk` (oem) profile with kiwi (f44 branch) +
  the T0.3 libkrun shims, AND injects:
  1. the local crosscut repo (`out/repo/aarch64`, unsigned → gpgcheck=0 at build);
  2. the crosscut config RPMs (`crosscut-release/repos/defaults/menu/extras`) +
     the 18 built flagship tools (NOT the `crosscut-default`/category metapackages —
     their ~550 pkg deps aren't all built yet);
  3. `patternType="onlyRequired"` (plusRecommended pulled a ~1853-pkg closure that
     overran the 100 GB builder disk);
  4. `systemctl preset-all` in kiwi `config.sh` (writable rootfs at build) — at
     firstboot the rootfs is read-only and preset-all fails, so posture must be
     baked at build time.
  5. `chmod u+s /usr/bin/newuidmap /usr/bin/newgidmap` in `config.sh`. Fedora
     ships these with `cap_setuid`/`cap_setgid` as FILE CAPABILITIES
     (`security.capability` xattrs), but the rootfs is synced via an rsync shim
     that strips `--xattrs` (the no-SELinux builder kernel can't relabel), so
     those caps are lost and every rootless container (the Security Labs
     containers + the IR/SIEM `podman-compose` stacks) fails with
     `newuidmap: write to uid_map failed: Operation not permitted`. The setuid
     mode bit survives the xattr-stripping rsync and `newuidmap`/`newgidmap` run
     safely setuid-root (they still enforce `/etc/subuid`/`/etc/subgid`).
     `build-liveiso.sh` does the same. Verified `-rwsr-xr-x` in the built image.
  6. the `xfce4-whiskermenu-plugin` package — installed and available to switch
     to manually, but NOT the default. Whisker was tried as the default panel
     menu and reverted: it flattened the Crosscut category and hid the nested
     sub-categories (Recon/Vuln/Web/C2/…). The panel keeps the stock
     `applicationsmenu`, which preserves those nested Crosscut sub-categories.
  7. a crosscut-owned `xfce4-panel.xml` shipped in `/etc/skel` and the `crosscut`
     user's `~/.config` (same skel mechanism used for xsettings). It sets
     `plugin-1` to the classic `applicationsmenu` (reverted from `whiskermenu`,
     see item 6) and adds a one-click red Root Terminal launcher to the bottom
     dock (panel-2), right after the normal terminal.
  9. base-image packages beyond the Fedora tool set: `7zip` (lets the
     `crosscut-extras` fetcher unpack `.7z` payloads, e.g. Merlin's AV-locked
     server archive), `wireguard-tools` (NetworkManager has native WireGuard
     support; complements the openvpn/openconnect clients already present), and
     `java-latest-openjdk-headless` (a JRE for the Android static-analysis Extras
     jadx/apktool/dex2jar, which are Java tools).
  8. the `crosscut-welcome` autostart entry
     (`/etc/xdg/autostart/crosscut-welcome.desktop`), so the one-time first-run
     welcome panel shows on first login (self-disables via the per-user flag
     `~/.config/crosscut/welcome-shown`).

## Boot evidence (observed on serial, 13:51 rebuild, root UUID 0a9c7ee9)
edk2 BdsDxe UEFI → grub2 → `Linux 7.3.10-300.fc45.aarch64` → systemd
`Welcome to crosscut 45 (crosscut)!` → `crosscut-check.service` → branded
`crosscut 45 (crosscut)` initial-setup prompt. An injected oneshot printed:
```
CROSSCUT_CHECK id=crosscut like=fedora pretty=crosscut 45 (crosscut)
CROSSCUT_TOOLS: amass sqlmap nikto bettercap        # + volatility3 as /usr/bin/vol, ncat
CROSSCUT_FW: default=crosscut                        # default-DROP zone
CROSSCUT_LISTEN: 0 non-loopback                      # no network listeners
CROSSCUT_SELINUX: Disabled                           # test-only (see caveat)
CROSSCUT_SSHD=disabled
```
Full capture: `out/appliance/aarch64-crosscut/boot-serial-{full.log,evidence.txt}`.

## Posture (S1–S3) — how 0 listeners was reached
- `crosscut-defaults` 85-preset disables the server/discovery daemons; `preset-all`
  at build applies them. Three daemons survived `disable` (activation-based) and are
  MASKED in `crosscut-defaults`: `rpcbind` (socket-activated), `avahi-daemon`
  (D-Bus-activated); `resolved` LLMNR/mDNS off via `resolved.conf.d` (stub DNS stays
  on loopback 127.0.0.53, not a network listener).
- sshd disabled; firewalld default zone = `crosscut` (target DROP).
- Operator caveat: default-DROP also blocks INBOUND offensive callbacks
  (reverse shells / C2, payload-delivery servers, Responder/ntlmrelayx). The
  opt-in `crosscut-fw` command (`status`/`listen`/`offense`/`lockdown`) opens
  ports at RUNTIME ONLY, so a reboot restores the default-DROP baseline — the
  persisted posture above is unchanged.

## Caveats (honest, for production)
1. **SELinux (enforcing needs a native SELinux builder — confirmed)**: the libkrun
   build VM has no SELinux, so kiwi's relabel is shimmed off and files ship with NO
   `security.selinux` xattr. Boot-tested the recovery paths: straight `enforcing=1`
   deadlocks PID1 (can't label /run to bootstrap); the correct two-stage autorelabel
   (permissive `enforcing=0` → fixfiles relabel → reboot) runs but the labels do NOT
   persist on the fully-unlabeled rootfs, so stage-2 enforcing still freezes PID1.
   => autorelabel cannot recover an unlabeled image; build-time labeling is required.
   Path: `image/build-crosscut-appliance-selinux.sh` on an SELinux+udev builder
   (applehv podman machine / bare metal / Koji). On this laptop the applehv route is
   blocked: podman runs one VM at a time, and stopping the libkrun default is
   permission-gated (user must run `podman machine stop/start` or grant it).
   Until then the image boots with `selinux=0` (unlabeled); everything else (identity,
   0 listeners, firewall, tools) holds.
2. **Tool coverage**: image carries the 5 config RPMs + 18 flagship tools, not the
   full catalog. Full `default` coverage needs the category/default metapackages
   installable = all ~550 `pkg` tools built (TD). Full `nmap` isn't in the image yet
   (only `nmap-ncat`); it's a Fedora pkg, trivially added once metapackages resolve.
3. **Builder disk**: a full-fat (`plusRecommended`) image needs >100 GB; keep
   `onlyRequired` or grow the podman VM disk. Freeing dead kiwi scratch between runs
   (`/var/tmp/kiwi-*`) matters.

## x86_64
The x86_64 package set is at parity (`out/repo/x86_64`, built on the x86_64 build host). Mirror
this script with `ARCH=x86_64` on the x86_64 build host for the x86_64 image (deferred).
