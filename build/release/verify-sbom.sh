#!/usr/bin/env bash
# DRAFT (P4/v1, gate G5) — SBOM verification / G5 evidence.
#
# For each artifact: re-derive the package manifest straight from the artifact
# and diff it against the recorded SBOM (fail on any drift), and confirm every
# inventory/SOURCES.tsv sha256 pin is recorded in the SBOM. Also re-checks the
# artifact's sha256 against its provenance when one exists.
#
# "Re-derive from the artifact": for a repo this is a genuinely independent scan
# of the on-disk *.rpm set; for an image it re-reads kiwi's *.packages manifest.
# ponytail: deep in-image extraction (rpm -qa on the mounted .raw) is a
# builder-side check needing loop devices — add there, not on this host.
# Read-only throughout.
set -euo pipefail
. "$(dirname "$0")/common.sh"

SBOMDIR="$ROOT/out/sbom"; PROVDIR="$ROOT/out/provenance"
rc=0

while IFS=$'\t' read -r kind id arch rv src primary; do
  sbom="$SBOMDIR/$id.sbom.json"
  echo "== $id ($kind, $arch)"
  if [ ! -f "$sbom" ]; then
    echo "  MISSING SBOM: $sbom — run build/release/sbom.sh first" >&2
    rc=1; continue
  fi
  # 1. manifest diff + SOURCES pin coverage (exits nonzero on drift).
  if ! emit_manifest "$kind" "$src" | $PY verify --sbom "$sbom" --sources "$SOURCES_TSV"; then
    rc=1
  fi
  # 2. artifact sha256 vs recorded provenance (if provenance was generated).
  prov="$PROVDIR/$id.provenance.json"
  if [ -f "$prov" ] && [ -f "$primary" ]; then
    want="$(python3 -I -c 'import json,sys;print(json.load(open(sys.argv[1]))["artifact_sha256"])' "$prov")"
    got="$(sha_of "$primary")"
    if [ "$want" != "$got" ]; then
      echo "  ARTIFACT DIGEST DRIFT: provenance=$want actual=$got" >&2; rc=1
    else
      echo "  artifact sha256 matches provenance: ${got:0:12}…"
    fi
  fi
done < <(discover_artifacts)   # process substitution: loop runs in this shell so rc persists

[ "$rc" -eq 0 ] && echo "verify-sbom: ALL OK" || echo "verify-sbom: DRIFT DETECTED" >&2
exit "$rc"
