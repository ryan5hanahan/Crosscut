#!/usr/bin/env bash
# DRAFT (P4/v1, gate G5) — shared helpers for the release scripts. Sourced, not
# run. Read-only w.r.t. everything under out/; writes only to out/sbom &
# out/provenance. No host tools beyond coreutils + python3 (both already used by
# the build). Paths are relative to the repo root (callers cd there first).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SOURCES_TSV="$ROOT/inventory/SOURCES.tsv"
PY="python3 -I $ROOT/build/release/sbomlib.py"

# Pinned target (RELEASEVER, FEDORA_BASE, FEDORA_BASE_DIGEST_*). KEY=value file,
# safe to source. Env already set (e.g. by make) wins.
# shellcheck disable=SC1091
[ -f "$ROOT/build/inputs/target.env" ] && . "$ROOT/build/inputs/target.env"

sha_of() {  # sha256 of a file, portable (Fedora sha256sum / macOS shasum)
  if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | awk '{print $1}'
  else shasum -a 256 "$1" | awk '{print $1}'; fi
}

git_commit() { git -C "$ROOT" rev-parse HEAD 2>/dev/null || echo "unknown"; }

# Enumerate build artifacts. One TAB-separated record per line:
#   kind  id  arch  releasever  manifest_source  primary_artifact
# kind=image: primary_artifact is the .raw disk image (or the .packages file if
#             no image was produced on this host, e.g. x86_64 ISO built elsewhere).
# kind=repo:  primary_artifact is repodata/repomd.xml (createrepo_c's signed root).
discover_artifacts() {
  local f dir base arch rv img d repomd
  for f in "$ROOT"/out/appliance/*/*.packages; do
    [ -e "$f" ] || continue
    dir="$(dirname "$f")"
    base="$(basename "$f" .packages)"; base="${base#Fedora.}"   # e.g. aarch64-45
    arch="${base%-*}"; rv="${base##*-}"
    img="${f%.packages}.raw"; [ -f "$img" ] || img="$f"
    printf 'image\tappliance-%s\t%s\t%s\t%s\t%s\n' \
      "$(basename "$dir")" "$arch" "$rv" "$f" "$img"
  done
  for d in "$ROOT"/out/repo/*/; do
    [ -d "$d" ] || continue
    repomd="$d/repodata/repomd.xml"; [ -f "$repomd" ] || continue
    arch="$(basename "$d")"
    printf 'repo\trepo-%s\t%s\t%s\t%s\t%s\n' \
      "$arch" "$arch" "${RELEASEVER:-unknown}" "${d%/}" "$repomd"
  done
}

# Print the NORMALISED pipe manifest for one artifact to stdout:
#   name|epoch|version|release|arch|disturl|license
emit_manifest() {  # $1=kind  $2=manifest_source
  case "$1" in
  image) cat "$2" ;;                        # kiwi *.packages is already this shape
  repo)
    local rpm fn nvra a rel nv ver name
    for rpm in "$2"/*.rpm; do
      [ -e "$rpm" ] || continue
      fn="$(basename "$rpm" .rpm)"          # name-ver-rel.arch
      a="${fn##*.}"; nvra="${fn%.*}"        # arch ; name-ver-rel
      rel="${nvra##*-}"; nv="${nvra%-*}"    # release ; name-ver
      ver="${nv##*-}"; name="${nv%-*}"      # version ; name
      printf '%s|(none)|%s|%s|%s|(none)|(none)\n' "$name" "$ver" "$rel" "$a"
    done ;;
  esac
}
