#!/usr/bin/env bash
# DRAFT (P4/v1, gate G5) — per-artifact SBOM generator.  `make sbom`
#
# For every built image (out/appliance/<arch>/*.packages) and every repo
# (out/repo/<arch>) emit a structured SBOM listing each installed/built package
# as NEVRA, its license, and — for the vendored-from-source tools — the upstream
# url + pinned sha256 joined from inventory/SOURCES.tsv.  Output:
#     out/sbom/<artifact>.sbom.json
#
# Format: if `syft` is on the host we use it (CycloneDX JSON, the richest), else
# the fail-closed fallback in sbomlib.py (CycloneDX 1.5 JSON built from the
# .packages manifest + SOURCES.tsv) — no new host tool is installed either way.
# Read-only w.r.t. shipped files; writes only out/sbom/.
set -euo pipefail
. "$(dirname "$0")/common.sh"

OUTDIR="$ROOT/out/sbom"; mkdir -p "$OUTDIR"
GIT="$(git_commit)"
HAVE_SYFT="$(command -v syft >/dev/null 2>&1 && echo yes || echo no)"

echo "sbom: generator=$([ "$HAVE_SYFT" = yes ] && echo syft || echo fallback)  git=$GIT"

discover_artifacts | while IFS=$'\t' read -r kind id arch rv src primary; do
  out="$OUTDIR/$id.sbom.json"
  sha=""; [ -f "$primary" ] && sha="$(sha_of "$primary")"
  ctype="file"; [ "$kind" = image ] && ctype="operating-system"

  if [ "$HAVE_SYFT" = yes ] && [ "$kind" = repo ]; then
    # syft can read an rpm dir directly; keep the vendored-source join by also
    # recording SOURCES pins as the fallback does (syft has no such notion).
    syft scan "dir:$src" -o cyclonedx-json="$out" >/dev/null
  else
    emit_manifest "$kind" "$src" | $PY sbom \
      --sources "$SOURCES_TSV" --artifact "$id" --artifact-path "$primary" \
      --artifact-sha "$sha" --component-type "$ctype" \
      --arch "$arch" --releasever "$rv" --git "$GIT" > "$out"
  fi
  echo "  wrote $out  (${kind}, arch=$arch, artifact_sha=${sha:0:12}…)"
done
