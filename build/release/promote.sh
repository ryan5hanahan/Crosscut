#!/usr/bin/env bash
# build/release/promote.sh -- atomically select an ACCEPTED snapshot as the local
# "current" (TH.3; SPEC §2.1 step 5, §10 step 5; REQUIREMENTS N16). Local only:
# nothing is uploaded, installed on the host, or written to physical media.
#
# Usage: build/release/promote.sh <DIGEST>        (or: make promote DIGEST=...)
set -euo pipefail
. "$(cd "$(dirname "$0")" && pwd)/snapshot-lib.sh"

digest="${1:-${DIGEST:-}}"
[ -n "$digest" ] || die "usage: $0 <DIGEST>  (assembled snapshots: ls $SNAP_STORE)"

snap="$SNAP_STORE/$digest"
[ -d "$snap" ] || die "unknown snapshot digest: $digest (not in $SNAP_STORE -- assemble it with snapshot.sh)"

# Reject a changed/unknown snapshot: recompute the content digest and require it
# to match BOTH the requested DIGEST and the snapshot's own recorded DIGEST.
# A flipped byte anywhere fails here.
actual=$(snapshot_digest "$snap")
[ "$actual" = "$digest" ] || die "snapshot content changed: requested $digest, recomputed $actual -- refusing"
[ -f "$snap/DIGEST" ] && [ "$(cat "$snap/DIGEST")" = "$digest" ] \
	|| die "recorded DIGEST missing or mismatched in $snap -- refusing"

# Require MATCHING GATE EVIDENCE: an accepted snapshot only (TH.3 "accepted
# private manifest only"; SPEC §10 step 5 "only a verified immutable snapshot").
# The gate/candidate flow (make candidate / G5, TA.1/TG.5) records acceptance as
# out/release/accepted/<digest> -- OUTSIDE the content-addressed tree so it never
# changes the snapshot bytes. No marker => unqualified build => promotion refused.
[ -f "$ACCEPTED_DIR/$digest" ] \
	|| die "no gate acceptance for $digest (expected $ACCEPTED_DIR/$digest). Run make candidate / G1-G5 first; refusing to promote an unqualified snapshot."

mkdir -p "$REL_ROOT"

# Idempotent: re-promoting the current selection is a harmless no-op (SPEC §2.1:
# "Repeating the same selection is harmless").
if [ -L "$CURRENT_LINK" ] && [ "$(readlink "$CURRENT_LINK")" = "snapshots/$digest" ]; then
	echo "promote: $digest is already current -- nothing to do."
	exit 0
fi

# Preserve the last known-good as 'previous' BEFORE switching (SPEC: retain the
# previous snapshot, keep it retrievable).
if [ -L "$CURRENT_LINK" ]; then
	atomic_symlink "$(readlink "$CURRENT_LINK")" "$PREVIOUS_LINK"
fi

# Atomic switch of 'current' (see atomic_symlink in snapshot-lib.sh). An
# interrupt leaves either the old current or the new one, never a
# partial/unverified selection (SPEC §2.1 step 5: "neither a partial candidate
# nor an unverified update may replace the last good release").
atomic_symlink "snapshots/$digest" "$CURRENT_LINK"

echo "promote: current  -> snapshots/$digest"
[ -L "$PREVIOUS_LINK" ] && echo "promote: previous -> $(readlink "$PREVIOUS_LINK")"
echo "Selected LOCALLY only; nothing was uploaded, installed on the host, or written to media."
echo "Roll back with:  make promote DIGEST=\$(basename \"\$(readlink $PREVIOUS_LINK)\")"
