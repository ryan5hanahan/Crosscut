#!/usr/bin/env bash
# parallel-build.sh — build several packages' RPMs concurrently, then index once.
#
# Each package builds in its own mock chroot (MOCK_UNIQUEEXT), so N builds run in
# parallel without colliding on the shared per-config root. The repo is indexed
# ONCE at the end (concurrent createrepo_c would race), so individual `make rpm`
# calls here must not self-index.
#
# Usage:
#   build/parallel-build.sh [-j JOBS] PKG [PKG ...]
#   build/parallel-build.sh [-j JOBS] < list-of-pkgs   # one per line
#
# JOBS defaults to half the CPUs (mock builds are CPU+IO heavy), min 2.
set -uo pipefail
cd "$(dirname "$0")/.."

ARCH=${ARCH:-aarch64}
REL=${RELEASEVER:-45}
BUILDER=${BUILDER_IMAGE:-crosscut-builder:${REL}-${ARCH}}
ENGINE=${CONTAINER_ENGINE:-podman}   # docker on the x86_64 build host, podman on the laptop

JOBS=""
if [ "${1:-}" = "-j" ]; then JOBS=$2; shift 2; fi
if [ -z "$JOBS" ]; then
	cpus=$( (nproc 2>/dev/null || sysctl -n hw.ncpu 2>/dev/null || echo 4) )
	JOBS=$(( cpus / 2 )); [ "$JOBS" -lt 2 ] && JOBS=2
fi

pkgs=("$@")
if [ ${#pkgs[@]} -eq 0 ]; then mapfile -t pkgs; fi           # read list from stdin
# drop blanks/comments
clean=(); for p in "${pkgs[@]}"; do case "$p" in ""|\#*) ;; *) clean+=("$p");; esac; done
pkgs=("${clean[@]}")
[ ${#pkgs[@]} -gt 0 ] || { echo "parallel-build: no packages given" >&2; exit 2; }

logdir=out/parallel-logs
mkdir -p "$logdir"
echo "parallel-build: ${#pkgs[@]} packages, $JOBS at a time -> logs in $logdir/"

# Build each package in its own chroot. One line per result on stdout.
printf '%s\n' "${pkgs[@]}" | xargs -P "$JOBS" -I '{}' sh -c '
	p="$1"
	if make rpm PKG="$p" MOCK_UNIQUEEXT="p_$p" >"out/parallel-logs/$p.log" 2>&1; then
		echo "BUILT  $p"
	else
		echo "FAILED $p  (out/parallel-logs/$p.log)"
	fi
' _ '{}' | tee "$logdir/.summary"

# Index the repo once, after all builds (concurrent createrepo_c would race).
echo "parallel-build: indexing out/repo/$ARCH ..."
volz=":z"; [ "$ENGINE" = podman ] || volz=""
"$ENGINE" run --rm --privileged -v "$PWD:/src$volz" -w /src "$BUILDER" \
	createrepo_c --update "/src/out/repo/$ARCH" >/dev/null 2>&1 || true

# grep -c prints "0" AND exits 1 on no match; piping through tr keeps a single
# clean integer (a bare `|| echo 0` would append a second line -> "0\n0").
built=$(grep -c '^BUILT'  "$logdir/.summary" 2>/dev/null | tr -dc 0-9); built=${built:-0}
failed=$(grep -c '^FAILED' "$logdir/.summary" 2>/dev/null | tr -dc 0-9); failed=${failed:-0}
echo "parallel-build: done — $built built, $failed failed"
[ "$failed" -eq 0 ]
