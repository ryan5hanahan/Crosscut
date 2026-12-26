#!/bin/sh
# Shared helpers for the crosscut local-update SNAPSHOT tooling (TH.3/TH.4, G2).
# Sourced by snapshot.sh / promote.sh / verify-update.sh. Pulls in the TEST
# signing settings from env.sh so the snapshot layer and the signing layer agree
# on ROOT / ARCH / REPODIR / pubkey name. `set -eu` is inherited from the caller.

# env.sh lives next to the invoking script (all live in build/release/). $0 is
# the top script, so its dir is build/release/ whether we are sourced directly
# or via this lib.
. "$(cd "$(dirname "$0")" && pwd)/env.sh"

# Assembled snapshots + the current/previous pointers + gate-acceptance markers.
# All under out/ (gitignored, regenerated) -- nothing here is committed.
REL_ROOT="${CROSSCUT_ROOT}/out/release"
SNAP_STORE="${REL_ROOT}/snapshots"
CURRENT_LINK="${REL_ROOT}/current"
PREVIOUS_LINK="${REL_ROOT}/previous"
ACCEPTED_DIR="${REL_ROOT}/accepted"

# Documented read-only mount point on an installed client, and the repo id +
# in-media repo subpath -- all taken from the sibling signing effort's
# crosscut-signed.repo.example so the snapshot and the client repo-def agree:
#   baseurl = file:///run/media/crosscut/repo/$basearch/
# The client mounts the snapshot RO at $SNAPSHOT_MOUNT; the signed repo for an
# arch sits at $SNAPSHOT_MOUNT/repo/<arch>/. Assembling/promoting writes nothing
# on the host.
SNAPSHOT_MOUNT="/run/media/crosscut"
REPO_ID="crosscut-signed"

die() { echo "ERROR: $*" >&2; exit 1; }

# Repoint a symlink to <target>, replacing an existing one WITHOUT descending
# into it when it already points at a directory. GNU `mv -fT` is an atomic
# rename(2) over the old symlink -- an interrupt leaves either the old link or
# the new one, never a partial state (the property promote.sh relies on). BSD mv
# (mac dev box) has no -T, so fall back to in-place `ln -sfn` (one call, sub-ms
# replace window; the Linux worker always takes the atomic path).
atomic_symlink() { # <target> <linkpath>
	tmp="${2}.tmp.$$"
	ln -s "$1" "$tmp"
	if ! mv -fT "$tmp" "$2" 2>/dev/null; then
		rm -f "$tmp"
		ln -sfn "$1" "$2"
	fi
}

# One sha256 backend for the whole toolchain (the Linux worker has sha256sum;
# shasum is the mac dev fallback). Both print "<hex>  <name>".
if command -v sha256sum >/dev/null 2>&1; then S256="sha256sum"
elif command -v shasum >/dev/null 2>&1; then S256="shasum -a 256"
else S256=""; fi

# Per-file sha256 manifest of a snapshot dir, over the content files only
# (the three generated side-files are excluded so they never cover themselves).
# Sorted + relative = deterministic regardless of mtimes or readdir order.
snapshot_manifest() { # <dir>  -> "<hex>  ./relpath" lines on stdout
	[ -n "$S256" ] || die "need sha256sum or shasum"
	( cd "$1" && find . -type f \
		! -name DIGEST ! -name SHA256SUMS ! -name ASSEMBLED -print0 \
		| LC_ALL=C sort -z | xargs -0 $S256 )
}

# Canonical content digest = sha256 of that manifest. Flip one byte in any
# content file and the digest changes; mtimes and assembly time do not affect it.
snapshot_digest() { # <dir>  -> hex digest on stdout
	snapshot_manifest "$1" | $S256 | awk '{print $1}'
}
