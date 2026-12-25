#!/usr/bin/env bash
#
# check.sh - nightly recipe freshness check for crosscut-extras (SPEC 7.1).
#
# Re-fetches every recipe's pinned URL(s) and fails (non-zero exit) when a URL
# is unreachable or a pinned SHA256 no longer matches - the known ceiling that
# archive checksums go stale when a vendor withdraws an old version. For `repo`
# recipes it re-fetches the GPG key and checks the pinned fingerprint.
#
# TODO_VERIFY=1 recipes are reported as SKIP (not yet pinned) and alias recipes
# are skipped to avoid re-downloading the same artifact twice. Downloads can be
# large (e.g. Burp ~466 MB); this is intended to run unattended at night.
#
set -uo pipefail

RECIPE_DIR=${CROSSCUT_EXTRAS_DIR:-/usr/share/crosscut/extras.d}

report() { printf '[%-5s] %s\n' "$1" "$2"; }
norm_fpr() { printf '%s' "$1" | tr -d ' :' | tr '[:lower:]' '[:upper:]'; }

# Download $1 and compare its sha256 to $2. Empty $2 => HEAD-only reachability.
# Prints a line and returns 0 (ok) or 1 (failure).
check_url() {
	local url=$1 want=$2 tmp got code
	if [ -z "$want" ]; then
		code=$(curl -fsIL --proto '=https' -o /dev/null -w '%{http_code}' "$url" 2>/dev/null) || code=000
		if [ "$code" = 200 ]; then
			report ok "reachable (no pin): $url"; return 0
		fi
		report FAIL "unreachable ($code): $url"; return 1
	fi
	tmp=$(mktemp) || { report FAIL "mktemp failed"; return 1; }
	if ! curl -fsL --proto '=https' -o "$tmp" "$url" 2>/dev/null; then
		report FAIL "download failed: $url"; rm -f "$tmp"; return 1
	fi
	got=$(sha256sum "$tmp" | awk '{print $1}')
	rm -f "$tmp"
	if [ "$got" = "$want" ]; then
		report ok "sha256 matches: $url"; return 0
	fi
	report FAIL "sha256 MISMATCH ($url): want $want got $got"; return 1
}

# Check one recipe. Exit status: 0 ok, 2 skipped, 1 failure.
check_recipe() {
	local path=$1 id rc=0 tmp fpr want
	id=$(basename "$path" .conf)
	unset NAME METHOD TODO_VERIFY ALIAS URL SHA256 \
		URL_x86_64 SHA256_x86_64 URL_aarch64 SHA256_aarch64 \
		URL_jar SHA256_jar GPG_KEY_URL GPG_FINGERPRINT REPO_PACKAGE
	# shellcheck disable=SC1090  # recipe path is composed from our own dir
	. "$path"
	if [ -n "${ALIAS:-}" ]; then
		report skip "$id: alias of ${ALIAS} (checked there)"; return 2
	fi
	if [ "${TODO_VERIFY:-0}" = 1 ]; then
		report skip "$id: TODO_VERIFY=1 (not yet pinned)"; return 2
	fi
	case "${METHOD:-}" in
		archive)
			[ -n "${URL_x86_64:-}" ]  && { check_url "$URL_x86_64"  "${SHA256_x86_64:-}"  || rc=1; }
			[ -n "${URL_aarch64:-}" ] && { check_url "$URL_aarch64" "${SHA256_aarch64:-}" || rc=1; }
			[ -n "${URL_jar:-}" ]     && { check_url "$URL_jar"     "${SHA256_jar:-}"     || rc=1; }
			[ -n "${URL:-}" ]         && { check_url "$URL"         "${SHA256:-}"         || rc=1; }
			;;
		repo)
			tmp=$(mktemp)
			if curl -fsL --proto '=https' -o "$tmp" "${GPG_KEY_URL:-}" 2>/dev/null \
				&& command -v gpg >/dev/null 2>&1; then
				fpr=$(norm_fpr "$(gpg --show-keys --with-colons --with-fingerprint "$tmp" \
					2>/dev/null | awk -F: '/^fpr:/{print $10; exit}')")
				want=$(norm_fpr "${GPG_FINGERPRINT:-}")
				if [ -n "$want" ] && [ "$fpr" = "$want" ]; then
					report ok "$id: GPG fingerprint matches"
				else
					report FAIL "$id: GPG fingerprint want $want got ${fpr:-none}"; rc=1
				fi
			else
				report FAIL "$id: could not fetch/verify GPG key"; rc=1
			fi
			rm -f "$tmp"
			;;
		*) report FAIL "$id: unknown METHOD '${METHOD:-}'"; rc=1 ;;
	esac
	return $rc
}

main() {
	[ -d "$RECIPE_DIR" ] || { echo "no recipe dir: $RECIPE_DIR" >&2; exit 1; }
	local path fail=0 skips=0 any=0
	for path in "$RECIPE_DIR"/*.conf; do
		[ -e "$path" ] || { echo "no recipes found" >&2; exit 1; }
		any=1
		# subshell: recipe variables must not leak into the next recipe
		( check_recipe "$path" )
		case $? in
			0) : ;;
			2) skips=$((skips + 1)) ;;
			*) fail=1 ;;
		esac
	done
	[ "$any" = 1 ] || { echo "no recipes found" >&2; exit 1; }
	echo "---"
	echo "skipped (todo/alias): $skips"
	if [ "$fail" -ne 0 ]; then
		echo "check.sh: FAILURES above" >&2
		exit 1
	fi
	echo "check.sh: all pinned recipes OK"
}

main "$@"
