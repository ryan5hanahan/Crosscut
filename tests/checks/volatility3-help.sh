#!/usr/bin/env bash
# Functional check: volatility3 help runs and self-identifies. test_id: volatility3-help
# The volatility3 package ships the `vol` entrypoint (also vol.py on some builds).
. "$(dirname "${BASH_SOURCE[0]}")/_lib.sh"
bin=$(resolve_bin vol vol.py volatility3)
out=$(run_capture "$bin" -h)
assert_match 'volatility|usage' "$out" "volatility3 -h runs and self-identifies"
