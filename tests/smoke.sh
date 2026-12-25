#!/usr/bin/env bash
#
# smoke.sh - profile-aware package/binary presence checks (SPEC G1).
#
# Given a profile (top|default), read tools.tsv and, for every tool in that
# profile whose delivery is SATISFIABLE IN THE REPO (its RPM is present in the
# x86_64 repo), assert the package is installed (and note whether its binary is
# on PATH). Tools not satisfiable from the repo are skipped, not failed, so the
# same check works on a partial repo (today: 18 built tool RPMs) and on a full
# one later. No hard-coded tool list: everything comes from tools.tsv + the repo.
#
# Usage:  smoke.sh <top|default> [tools.tsv] [repo_dir]
# Exit:   0 = every satisfiable tool present; 1 = one or more missing; 2 = usage.
#
set -euo pipefail

here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
profile=${1:-}
tsv=${2:-$here/../tools.tsv}
repo=${3:-${CROSSCUT_REPO:-$here/../out/repo/$(uname -m)}}

case "$profile" in
	top|default) ;;
	*) echo "usage: $0 <top|default> [tools.tsv] [repo_dir]" >&2; exit 2 ;;
esac
[ -f "$tsv" ]  || { echo "smoke: no tools.tsv at $tsv" >&2; exit 2; }
[ -d "$repo" ] || { echo "smoke: no repo dir at $repo" >&2; exit 2; }

# --- Build the set of package names actually available in the repo ----------
# Prefer rpm (exact %{NAME}); fall back to stripping the NVRA off the filename
# (name may contain dashes, so strip exactly -VER-REL.ARCH.rpm from the end).
avail=$(mktemp)
trap 'rm -f "$avail"' EXIT
if command -v rpm >/dev/null 2>&1; then
	rpm -qp --qf '%{NAME}\n' "$repo"/*.rpm 2>/dev/null | sort -u >"$avail"
else
	for f in "$repo"/*.rpm; do
		basename "$f"
	done | sed -E 's/-[^-]+-[^-]+\.(noarch|x86_64|aarch64|src)\.rpm$//' \
	     | sort -u >"$avail"
fi
in_repo() { grep -qxF "$1" "$avail"; }

have_rpm=0; command -v rpm >/dev/null 2>&1 && have_rpm=1

echo "== crosscut smoke: profile=$profile repo=$repo =="
printf '%-24s %-10s %-9s %s\n' TOOL PACKAGE BINARY RESULT

checked=0 present=0 missing=0 skipped=0 fail=0

# Column order in tools.tsv: 1 id  2 tool  3.. 7 sets ... 10 rpm
while IFS=$'\t' read -r id tool _ _ _ _ sets _ _ pkg _; do
	[ "$id" = id ] && continue        # header
	[ -n "${pkg:-}" ] || continue
	# profile membership: sets is a comma list that may contain top/default
	case ",$sets," in *",$profile,"*) : ;; *) continue ;; esac

	if ! in_repo "$pkg"; then
		skipped=$((skipped+1)); continue   # not satisfiable in this repo
	fi
	checked=$((checked+1))

	# package presence (primary assertion)
	pkg_ok=no
	if [ "$have_rpm" = 1 ]; then
		rpm -q "$pkg" >/dev/null 2>&1 && pkg_ok=yes
	fi
	# binary presence (informational; the `tool` column is the command name
	# but some packages ship a differently-named binary, so this never fails
	# a row on its own).
	bin_ok=no
	command -v "$tool" >/dev/null 2>&1 && bin_ok=yes

	# A row passes if the package is installed, or (no rpm available) its
	# binary is on PATH.
	if [ "$pkg_ok" = yes ] || { [ "$have_rpm" = 0 ] && [ "$bin_ok" = yes ]; }; then
		res=PASS; present=$((present+1))
	else
		res=MISSING; missing=$((missing+1)); fail=1
	fi
	printf '%-24s %-10s %-9s %s\n' "$tool" "$pkg_ok" "$bin_ok" "$res"
done <"$tsv"

echo "---"
echo "profile=$profile  satisfiable=$checked  present=$present  missing=$missing  skipped(not-in-repo)=$skipped"
[ "$fail" = 0 ] && echo "SMOKE PASS" || echo "SMOKE FAIL"
exit "$fail"
