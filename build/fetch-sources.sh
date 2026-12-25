#!/usr/bin/env bash
# Reproducible source fetch. Reads the pinned manifest inventory/SOURCES.tsv and
# downloads every vendored upstream source at its pinned version into
# packages/<id>/<filename>, verifying each against the pinned sha256. A clean
# clone + `make fetch-sources` + the normal build reproduces the system faithfully.
#
# Faithful by construction: a download whose sha256 != the pin is REJECTED, so the
# bytes that build are exactly the pinned ones (fail-closed). Already-present,
# matching files are left alone (idempotent).
set -euo pipefail
cd "$(dirname "$0")/.."
man=inventory/SOURCES.tsv
[ -f "$man" ] || { echo "missing $man" >&2; exit 1; }

sha_of() { if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | awk '{print $1}'
           else shasum -a 256 "$1" | awk '{print $1}'; fi; }

only="${1:-}"   # optional: fetch just one id
ok=0 cached=0 todo=0 fail=0
while IFS=$'\t' read -r id ver fn sha url; do
  case "$id" in '#'*|'') continue;; esac
  [ -n "$only" ] && [ "$id" != "$only" ] && continue
  if [ "$url" = TODO ] || [ -z "$url" ]; then
    echo "TODO (no pinned URL yet): $id"; todo=$((todo+1)); continue
  fi
  dir="packages/$id"; dest="$dir/$fn"; mkdir -p "$dir"
  if [ -f "$dest" ] && [ "$(sha_of "$dest")" = "$sha" ]; then cached=$((cached+1)); continue; fi
  echo "fetch $id $ver -> $dest"
  if ! curl -fL --proto '=https' --tlsv1.2 -o "$dest.tmp" "$url"; then
    echo "  DOWNLOAD FAILED: $id ($url)" >&2; rm -f "$dest.tmp"; fail=$((fail+1)); continue
  fi
  got=$(sha_of "$dest.tmp")
  if [ "$got" != "$sha" ]; then
    echo "  SHA256 MISMATCH $id: pinned $sha got $got (NOT a faithful source)" >&2
    rm -f "$dest.tmp"; fail=$((fail+1)); continue
  fi
  mv "$dest.tmp" "$dest"; ok=$((ok+1))
done < "$man"

echo "fetch-sources: fetched=$ok cached=$cached todo=$todo failed=$fail"
if [ "$todo" -gt 0 ]; then
  echo "note: $todo sources have no pinned URL yet (url=TODO in $man) — cannot fully reproduce until filled." >&2
fi
[ "$fail" -eq 0 ] || { echo "fetch-sources: FAILURES above" >&2; exit 1; }
