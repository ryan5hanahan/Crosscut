#!/usr/bin/env bash
#
# container-validate.sh - the G1 install check, run INSIDE a clean
# fedora:45 container with the x86_64 repo mounted. Invoked by run.sh;
# not meant to be run on a host directly. Asserts (does not merely print):
#   1. install the 5 config RPMs (release-stack swap) -> os-release ID=crosscut
#   2. install the 18 built tool RPMs -> each tool's binary/package present
#   3. crosscut-extras list runs and lists 22 recipes; menu files installed
#   4. G1 semantics: removing an expected tool RPM FAILS its presence check;
#      tools merely absent-from-repo do NOT falsely fail it
#
set -uo pipefail
ROOT=${CROSSCUT_ROOT:-/crosscut}
REPO=$ROOT/out/repo/$(uname -m)
TESTS=$ROOT/tests
# --releasever=45 pins metalink to repo=fedora-45 so the Fedora repos keep
# resolving after the release swap removes fedora-release (which would
# otherwise leave $releasever derived from crosscut's os-release).
DNF="dnf -y --releasever=45 --nogpgcheck --setopt=*.skip_if_unavailable=True"
REPO_SAVE=/tmp/fedora-repos.save

fails=0
pass(){ echo "PASS: $*"; }
fail(){ echo "FAIL: $*"; fails=$((fails+1)); }
section(){ echo; echo "################ $* ################"; }

CONFIG_RPMS="crosscut-release crosscut-repos crosscut-defaults crosscut-menu crosscut-extras"
TOOL_RPMS="amass naabu chisel bettercap exploitdb crunch netdiscover dirb nikto sqlmap commix recon-ng spiderfoot theharvester hashid volatility3 wifite responder"

section "0. environment + local repo (gpgcheck=0; our RPMs are unsigned)"
echo "arch=$(uname -m)  repo=$REPO"
[ -d "$REPO" ] && pass "repo dir present" || { fail "repo dir missing"; exit 1; }
echo "repo contains $(ls "$REPO"/*.rpm 2>/dev/null | wc -l | tr -d ' ') RPMs"
# Named crosscut-validate (NOT crosscut-local) so crosscut-repos' own
# crosscut-local.repo cannot clobber or disable it mid-transaction.
cat >/etc/yum.repos.d/crosscut-validate.repo <<EOF
[crosscut-validate]
name=crosscut local validation repo
baseurl=file://$REPO/
enabled=1
gpgcheck=0
EOF
$DNF --disablerepo=crosscut-validate makecache >/dev/null 2>&1 || true
$DNF repoquery --repoid=crosscut-validate --qf '%{name}' >/dev/null 2>&1 \
	&& pass "crosscut-validate repo usable" || echo "note: repoquery warned (continuing)"

section "1. install 5 config RPMs (release-stack swap) + os-release"
# The swap erases fedora-release*, which OWNS the Fedora .repo files. Save them
# first and restore after, so Stage 2 can still pull tool dependencies (perl,
# python3 modules, libpcap, aircrack-ng, ...) from the Fedora repos. A real
# crosscut host already carries these; the container must re-reach them.
mkdir -p "$REPO_SAVE"
cp -a /etc/yum.repos.d/fedora*.repo "$REPO_SAVE"/ 2>/dev/null || true
echo "saved $(ls "$REPO_SAVE" 2>/dev/null | wc -l | tr -d ' ') fedora repo files"
# crosscut-release Conflicts fedora-release; --allowerasing performs the swap.
if $DNF install --allowerasing $CONFIG_RPMS; then
	pass "dnf install of config RPMs (with --allowerasing) succeeded"
else
	fail "dnf install of config RPMs failed"
fi
for p in $CONFIG_RPMS; do
	rpm -q "$p" >/dev/null 2>&1 && pass "config rpm installed: $p" || fail "config rpm NOT installed: $p"
done
rpm -q fedora-release >/dev/null 2>&1 && fail "fedora-release still present (swap incomplete)" \
	|| pass "fedora-release erased by swap"
ID=""; . /etc/os-release 2>/dev/null || true
[ "$ID" = crosscut ] && pass "os-release ID=crosscut" || fail "os-release ID='$ID' (want crosscut)"

section "2. install 18 built tool RPMs + binary/package presence"
# Restore the Fedora repo files the swap removed, so tool deps resolve.
cp -a "$REPO_SAVE"/*.repo /etc/yum.repos.d/ 2>/dev/null || true
echo "fedora repos present after restore: $(ls /etc/yum.repos.d/fedora*.repo 2>/dev/null | wc -l | tr -d ' ')"
$DNF makecache >/dev/null 2>&1 || true
# Install the 18 built tool RPMs by FILE PATH, not by name. dnf5 has been
# observed to silently drop an available, non-conflicting package (e.g.
# hashid) from a large multi-NAME install; installing the exact files forces
# every requested RPM into the transaction and matches "install the 18 built
# tool RPMs" literally. The -[0-9]* glob selects the real package and excludes
# the -debuginfo/-debugsource subpackages.
TOOL_FILES=""
for t in $TOOL_RPMS; do
	f=$(ls "$REPO/$t"-[0-9]*.rpm 2>/dev/null | head -1)
	[ -n "$f" ] && TOOL_FILES="$TOOL_FILES $f" || fail "no RPM file for tool: $t"
done
echo "installing $(echo $TOOL_FILES | wc -w | tr -d ' ') tool RPM files"
if $DNF install $TOOL_FILES; then
	pass "dnf install of 18 tool RPMs succeeded"
else
	fail "dnf install of 18 tool RPMs failed"
fi
# binary present := command -v <tool>, else the package owns an executable in a bin dir
bin_present(){ # pkg tool
	local pkg=$1 tool=$2 f
	command -v "$tool" >/dev/null 2>&1 && return 0
	while IFS= read -r f; do
		case "$f" in */bin/*|*/sbin/*) [ -x "$f" ] && return 0 ;; esac
	done < <(rpm -ql "$pkg" 2>/dev/null)
	return 1
}
for pkg in $TOOL_RPMS; do
	if rpm -q "$pkg" >/dev/null 2>&1; then
		if bin_present "$pkg" "$pkg"; then pass "tool present (pkg+binary): $pkg"
		else fail "tool pkg installed but no executable found: $pkg"; fi
	else
		fail "tool pkg NOT installed: $pkg"
	fi
done

section "3. crosscut-extras list (22 recipes) + crosscut-menu files"
if extras_out=$(crosscut-extras list 2>&1); then
	pass "crosscut-extras list ran (exit 0)"
	# recipe rows := second column is available/installed (optionally *)
	n=$(printf '%s\n' "$extras_out" | awk 'NR>1 && $2 ~ /^(available|installed)\*?$/' | wc -l | tr -d ' ')
	[ "$n" = 22 ] && pass "crosscut-extras lists 22 recipes" || fail "crosscut-extras lists $n recipes (want 22)"
else
	fail "crosscut-extras list failed"; printf '%s\n' "$extras_out" | head
fi
ls /usr/share/desktop-directories/crosscut.directory >/dev/null 2>&1 \
	&& pass "menu .directory installed (crosscut.directory)" || fail "crosscut.directory missing"
dcount=$(ls /usr/share/applications/crosscut-*.desktop 2>/dev/null | wc -l | tr -d ' ')
[ "$dcount" -gt 0 ] && pass "menu .desktop files installed ($dcount crosscut-*.desktop)" || fail "no crosscut-*.desktop files"
ls /etc/xdg/menus/applications-merged/crosscut.menu >/dev/null 2>&1 \
	&& pass "XDG menu installed (crosscut.menu)" || fail "crosscut.menu missing"

section "4. G1 semantics (smoke.sh top)"
# (a) Baseline: only 18 of the 80 'top' tools are built/installed; the other
#     ~62 are absent-from-repo and MUST be skipped, so smoke must PASS here.
if bash "$TESTS/smoke.sh" top "$ROOT/tools.tsv" "$REPO"; then
	pass "G1: baseline smoke PASS (unrelated absent tools do NOT falsely fail)"
else
	fail "G1: baseline smoke unexpectedly FAILED"
fi

# (b) Remove an expected, installed tool; smoke must now FAIL and name it.
victim=dirb
echo "--- removing expected tool: $victim ---"
rpm -e --nodeps "$victim" 2>/dev/null || $DNF remove "$victim" >/dev/null 2>&1
rpm -q "$victim" >/dev/null 2>&1 && fail "could not remove $victim" || echo "$victim removed"
if bash "$TESTS/smoke.sh" top "$ROOT/tools.tsv" "$REPO" >/tmp/smoke_after.txt 2>&1; then
	fail "G1: smoke still PASSED after removing $victim (should fail)"
	cat /tmp/smoke_after.txt
else
	if grep -qE "^$victim .*MISSING" /tmp/smoke_after.txt; then
		pass "G1: removing expected tool ($victim) makes its presence check FAIL"
	else
		fail "G1: smoke failed but did not flag $victim as MISSING"; cat /tmp/smoke_after.txt
	fi
fi

# (c) Restore, so the harness is re-runnable and ends clean.
$DNF install "$(ls "$REPO/$victim"-[0-9]*.rpm | head -1)" >/dev/null 2>&1 && rpm -q "$victim" >/dev/null 2>&1 \
	&& pass "restored $victim (smoke re-runnable)" || echo "note: could not restore $victim"

section "4b. functional checks (tests/checks/*.sh)"
for c in "$TESTS"/checks/*.sh; do
	b=$(basename "$c"); [ "$b" = _lib.sh ] && continue
	echo "--- $b ---"
	out=$(bash "$c" 2>&1); rc=$?
	printf '%s\n' "$out"
	case $rc in
		0) pass "functional check: $b" ;;
		77) echo "SKIP: $b (tool not installed)" ;;
		*) fail "functional check: $b" ;;
	esac
done

section "RESULT"
if [ "$fails" = 0 ]; then echo "CONTAINER-VALIDATE PASS (0 failures)"; exit 0
else echo "CONTAINER-VALIDATE FAIL ($fails failures)"; exit 1; fi
