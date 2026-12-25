#!/usr/bin/env bash
#
# boot-test.sh - firmware/desktop/posture evidence (SPEC G3).
#
# !!! RUN THIS AGAINST THE BOOTED crosscut IMAGE/VM, NOT A CONTAINER. !!!
# A container shares the host kernel and has no firewalld/SELinux/init of its
# own, so firewalld zones, SELinux mode and listening-socket posture cannot be
# validated inside one. This is why the container harness (automation/run.sh)
# does NOT run these checks; they belong to `make test-iso` on a disposable
# QEMU guest (x86_64: SeaBIOS + OVMF; aarch64: edk2 UEFI). Authored here,
# executed there.
#
# Checks (each an observed assertion, not a print):
#   1. os-release ID == crosscut
#   2. firewalld default zone == crosscut, and that zone's target == DROP
#   3. SELinux is Enforcing
#   4. No unexpected listening sockets (ss -tulpnH) beyond a loopback allowlist
#
# Exit: 0 all pass; 1 any fail; 2 wrong environment (looks like a container).
#
set -uo pipefail
fail=0
note() { printf '[%s] %s\n' "$1" "$2"; }
ok()   { note PASS "$1"; }
bad()  { note FAIL "$1"; fail=1; }

# --- Guard: refuse to run inside a container (results would be meaningless) --
if [ -f /run/.containerenv ] || [ -f /.dockerenv ] || grep -qa 'container=' /proc/1/environ 2>/dev/null; then
	echo "boot-test: refusing to run inside a container; run on the booted image/VM." >&2
	exit 2
fi

# --- 1. os-release identity --------------------------------------------------
if [ -r /etc/os-release ]; then
	# shellcheck disable=SC1091
	ID=""; . /etc/os-release
	[ "$ID" = crosscut ] && ok "os-release ID=crosscut" || bad "os-release ID='$ID' (want crosscut)"
else
	bad "no /etc/os-release"
fi

# --- 2. firewalld default zone == crosscut, target DROP ----------------------
if command -v firewall-cmd >/dev/null 2>&1; then
	dz=$(firewall-cmd --get-default-zone 2>/dev/null || echo '?')
	[ "$dz" = crosscut ] && ok "firewalld default zone=crosscut" || bad "firewalld default zone='$dz' (want crosscut)"
	tgt=$(firewall-cmd --permanent --zone=crosscut --get-target 2>/dev/null || echo '?')
	[ "$tgt" = DROP ] && ok "crosscut zone target=DROP" || bad "crosscut zone target='$tgt' (want DROP)"
else
	bad "firewall-cmd not found (firewalld not installed/running)"
fi

# --- 3. SELinux enforcing ----------------------------------------------------
if command -v getenforce >/dev/null 2>&1; then
	mode=$(getenforce 2>/dev/null || echo '?')
	[ "$mode" = Enforcing ] && ok "SELinux Enforcing" || bad "SELinux mode='$mode' (want Enforcing)"
else
	bad "getenforce not found"
fi

# --- 4. No unexpected listening sockets --------------------------------------
# Default-deny inbound posture: nothing should listen on a routable address.
# Loopback (127.0.0.0/8, ::1) listeners are allowed. Tune ALLOW_RE for the
# reference image's intended services if any are added.
ALLOW_RE=${ALLOW_RE:-'127\.0\.0\.|\[::1\]|^$'}
if command -v ss >/dev/null 2>&1; then
	# ss -tulpnH: TCP+UDP listening, numeric, no header. Keep only the local
	# address:port column, drop loopback/allowed.
	listeners=$(ss -tulpnH 2>/dev/null \
		| awk '{print $5}' \
		| grep -vE "$ALLOW_RE" || true)
	if [ -z "$listeners" ]; then
		ok "no unexpected listening sockets"
	else
		bad "unexpected listening sockets:"
		printf '    %s\n' $listeners
	fi
else
	bad "ss not found (iproute2 missing)"
fi

echo "---"
[ "$fail" = 0 ] && echo "BOOT-TEST PASS" || echo "BOOT-TEST FAIL"
exit "$fail"
