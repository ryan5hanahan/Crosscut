#!/bin/sh
# TB.2 — verify Fedora providers for the catalog against the pinned F45 target.
# Runs INSIDE the builder container (has dnf + the pinned F45 repos). Emits
# inventory/providers.tsv: id<TAB>rpm<TAB>arches for every tool whose id (or its
# current rpm) EXACTLY matches a real Fedora package name on either arch.
#
# Exact-name only, on purpose: a same-name-but-unrelated provider must not count
# as coverage [SPEC §4], so no fuzzy matching — name!=rpm tools stay an explicit
# gap for TB.3 to resolve (pkg/equiv/fetch/skip).
#
# Usage (from repo root, via the Makefile `providers` target):
#   <engine> run --rm -v $PWD:/src -w /src <builder> sh build/verify-providers.sh
set -eu
cd /src
work=out/inventory; mkdir -p "$work"
aa="$work/f45-names.aarch64"; xx="$work/f45-names.x86_64"

echo ">> querying Fedora 45 package names (aarch64)..." >&2
dnf -q repoquery --qf '%{name}\n' '*' 2>/dev/null | sort -u > "$aa"
echo ">> querying Fedora 45 package names (x86_64, --forcearch)..." >&2
dnf -q repoquery --forcearch=x86_64 --qf '%{name}\n' '*' 2>/dev/null | sort -u > "$xx"
echo ">> aarch64 names: $(wc -l < "$aa")  x86_64 names: $(wc -l < "$xx")" >&2

# For each tool: candidate = current rpm if set, else the id. Emit when the
# candidate is a real package on at least one arch, with the arch list.
awk -F'\t' -v aaf="$aa" -v xxf="$xx" '
  BEGIN{ while((getline n < aaf)>0) A[n]=1; while((getline n < xxf)>0) X[n]=1 }
  NR==1 { next }                                  # header
  {
    id=$1; rpm=$10; cand=(rpm==""?id:rpm);
    a=(cand in A); x=(cand in X);
    if(a||x){
      arches=(a&&x)?"x86_64,aarch64":(x?"x86_64":"aarch64");
      print id "\t" cand "\t" arches
    }
  }' tools.tsv | sort -u > inventory/providers.tsv
echo ">> name-exact providers: $(wc -l < inventory/providers.tsv)" >&2

# Pass 2: for tools NOT resolved by name, match the BINARY a package ships
# (*/bin/<id>). A package shipping /usr/bin/<id> IS that tool — strong identity
# evidence, not a name coincidence, so this stays within the no-false-coverage
# rule. Needs filelists (slower); one pass per arch.
resolved="$work/.resolved"; cut -f1 inventory/providers.tsv | sort -u > "$resolved"
todo="$work/.todo"
awk -F'\t' 'NR>1{print $1}' tools.tsv | sort -u | comm -23 - "$resolved" > "$todo"
echo ">> binary-matching $(wc -l < "$todo") unresolved tools (filelists; slow)..." >&2
: > "$work/providers-bin.tsv"
while IFS= read -r id; do
  pa=$(dnf -q repoquery --qf '%{name}' --file "*/bin/$id" 2>/dev/null | head -1)
  px=$(dnf -q repoquery --forcearch=x86_64 --qf '%{name}' --file "*/bin/$id" 2>/dev/null | head -1)
  [ -z "$pa$px" ] && continue
  rpm="${pa:-$px}"
  if [ -n "$pa" ] && [ -n "$px" ]; then arch="x86_64,aarch64";
  elif [ -n "$px" ]; then arch="x86_64"; else arch="aarch64"; fi
  printf '%s\t%s\t%s\n' "$id" "$rpm" "$arch" >> "$work/providers-bin.tsv"
done < "$todo"
echo ">> binary-matched: $(wc -l < "$work/providers-bin.tsv")" >&2

cat "$work/providers-bin.tsv" >> inventory/providers.tsv
sort -u inventory/providers.tsv -o inventory/providers.tsv
echo ">> providers total: $(wc -l < inventory/providers.tsv) of $(($(wc -l < tools.tsv)-1)) tools" >&2
