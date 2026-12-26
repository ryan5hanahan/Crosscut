#!/usr/bin/env bash
# DRAFT (P4/v1, gate G5) — per-artifact provenance generator.
#
# Emits out/provenance/<artifact>.provenance.json attesting HOW each artifact
# was built: git commit, RELEASEVER, arch, the pinned builder image digest, the
# build timestamp, the SOURCES.tsv digest, and the artifact's own sha256.
# Read-only w.r.t. shipped files; writes only out/provenance/.
set -euo pipefail
. "$(dirname "$0")/common.sh"

OUTDIR="$ROOT/out/provenance"; mkdir -p "$OUTDIR"
GIT="$(git_commit)"
SRC_SHA="$(sha_of "$SOURCES_TSV")"
# Build timestamp: override with BUILD_TIMESTAMP, else the builder's last commit
# time (reproducible), else now.
TS="${BUILD_TIMESTAMP:-$(git -C "$ROOT" show -s --format=%cI HEAD 2>/dev/null || true)}"

echo "provenance: git=$GIT sources_tsv_sha256=${SRC_SHA:0:12}…"

discover_artifacts | while IFS=$'\t' read -r kind id arch rv src primary; do
  out="$OUTDIR/$id.provenance.json"
  sha=""; [ -f "$primary" ] && sha="$(sha_of "$primary")"
  # Builder digest pinned per-arch in target.env (FEDORA_BASE_DIGEST_<ARCH>).
  var="FEDORA_BASE_DIGEST_$(echo "$arch" | tr '[:lower:]' '[:upper:]')"
  digest="${!var:-unpinned}"

  $PY provenance --sources "$SOURCES_TSV" \
    --artifact "$id" --artifact-path "$primary" --artifact-sha "$sha" \
    --git "$GIT" --releasever "$rv" --arch "$arch" \
    --builder-digest "$digest" --fedora-base "${FEDORA_BASE:-}" \
    --sources-sha "$SRC_SHA" --timestamp "$TS" > "$out"
  echo "  wrote $out  (builder=${digest##*@}, artifact_sha=${sha:0:12}…)"
done
