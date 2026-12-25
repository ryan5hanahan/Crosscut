#!/usr/bin/env bash
# Functional check: amass reports a version. test_id: amass-version
# amass has changed its version flag across releases; try the known spellings.
. "$(dirname "${BASH_SOURCE[0]}")/_lib.sh"
bin=$(resolve_bin amass)
out=$(run_capture "$bin" -version)
printf '%s' "$out" | grep -qiE '[0-9]+\.[0-9]+' || out=$(run_capture "$bin" --version)
printf '%s' "$out" | grep -qiE '[0-9]+\.[0-9]+' || out=$(run_capture "$bin" version)
assert_match 'v?[0-9]+\.[0-9]+' "$out" "amass reports a version"
