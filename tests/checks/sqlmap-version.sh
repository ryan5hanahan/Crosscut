#!/usr/bin/env bash
# Functional check: sqlmap prints a sane version string. test_id: sqlmap-version
. "$(dirname "${BASH_SOURCE[0]}")/_lib.sh"
bin=$(resolve_bin sqlmap)
out=$(run_capture "$bin" --version)
assert_match '[0-9]+\.[0-9]+' "$out" "sqlmap --version reports a version"
