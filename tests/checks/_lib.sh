#!/usr/bin/env bash
# Shared helpers for tests/checks/*.sh functional checks.
# Each check is tiny and assert-based. Keyed by filename: tools.tsv `test_id`
# may point at <test_id>.sh once these are wired in.
#
# Conventions:  exit 0 = PASS, 1 = FAIL, 77 = SKIP (tool not installed).
set -euo pipefail

# resolve_bin NAME [ALT...] -> prints path of first command found, or skips.
resolve_bin() {
	local b
	for b in "$@"; do
		if command -v "$b" >/dev/null 2>&1; then command -v "$b"; return 0; fi
	done
	echo "SKIP: none of [$*] installed" >&2
	exit 77
}

# run_capture -- run "$@", capture stdout+stderr, never abort on nonzero.
run_capture() { "$@" 2>&1 || true; }

# assert_match PATTERN TEXT MSG
assert_match() {
	if printf '%s' "$2" | grep -qiE "$1"; then
		echo "PASS: $3"
	else
		echo "FAIL: $3"
		echo "----- output was -----"
		printf '%s\n' "$2" | head -20
		exit 1
	fi
}
