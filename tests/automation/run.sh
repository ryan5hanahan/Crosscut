#!/usr/bin/env bash
#
# run.sh - local orchestrator for the container-runnable crosscut checks.
# No hosted runner. Spins a clean fedora:45 container, mounts the project
# read-only and the x86_64 repo, and runs container-validate.sh (the G1
# install check). All output is tee'd to tests/automation/validate.log.
#
# Usage:  tests/automation/run.sh [project_root]
# Env:    IMAGE (default registry.fedoraproject.org/fedora:45)
#         PLATFORM (default linux/amd64 -- the repo is x86_64)
#
set -uo pipefail

here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
ROOT=${1:-$(cd "$here/../.." && pwd)}
IMAGE=${IMAGE:-registry.fedoraproject.org/fedora:45}
PLATFORM=${PLATFORM:-linux/amd64}
LOG=$here/validate.log

[ -d "$ROOT/out/repo" ] || { echo "run.sh: no repo under $ROOT/out/repo" >&2; exit 2; }
[ -f "$ROOT/tests/automation/container-validate.sh" ] || { echo "run.sh: container-validate.sh missing" >&2; exit 2; }

echo "run.sh: image=$IMAGE platform=$PLATFORM root=$ROOT"
echo "run.sh: log -> $LOG"

# Project mounted read-only (never modify repo/tools.tsv/packages). The
# container writes nothing back; evidence is captured here via tee.
set -o pipefail
docker run --rm --platform "$PLATFORM" \
	-v "$ROOT":/crosscut:ro \
	-e CROSSCUT_ROOT=/crosscut \
	"$IMAGE" \
	bash /crosscut/tests/automation/container-validate.sh 2>&1 | tee "$LOG"
rc=${PIPESTATUS[0]}

echo
echo "run.sh: container-validate exit=$rc (full log: $LOG)"
exit "$rc"
