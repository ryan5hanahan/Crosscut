#!/usr/bin/env bash
# build/release/snapshot.sh -- assemble a self-contained, SIGNED local-update
# SNAPSHOT from the signed repo (TH.4, G2; SPEC §10.1; REQUIREMENTS F35/S10).
#
# Consumes the SIGNED out/repo/<arch> produced by build/release/sign.sh:
#   - signed *.rpm            (rpm --addsign with the TEST key)
#   - repodata/repomd.xml     + repodata/repomd.xml.asc (detached metadata sig)
#   - RPM-GPG-KEY-crosscut-test (exported pubkey, $PUBKEY_BASENAME)
# Produces out/release/snapshots/<digest>/ -- a frozen, content-addressed tree
# that a client mounts READ-ONLY at /var/lib/crosscut/snapshot and dnf-upgrades
# from, using ONLY this snapshot + trusted Fedora sources.
#
# Fail-closed: a missing signature, pubkey or repomd is fatal -- never fall back
# to an unsigned out/repo [SPEC §2 N1/N5, §10 step 2].
#
# Usage: build/release/snapshot.sh        (ARCH=... to override; defaults to host)
set -euo pipefail
. "$(cd "$(dirname "$0")" && pwd)/snapshot-lib.sh"

tmpgnupg="" staging=""
trap 'rm -rf "$tmpgnupg" "$staging" 2>/dev/null || true' EXIT

REPO="$REPODIR"
[ -d "$REPO" ] || die "signed repo not found: $REPO (run 'make repo' then build/release/sign.sh)"

repomd="$REPO/repodata/repomd.xml"
repomd_sig="$REPO/repodata/repomd.xml.asc"
pubkey="$REPO/$PUBKEY_BASENAME"

[ -f "$repomd" ]     || die "no repomd.xml in $REPO/repodata ('make repo' first)"
[ -f "$repomd_sig" ] || die "no repomd.xml.asc -- repo metadata is UNSIGNED. Run build/release/sign.sh (S10). Refusing to snapshot unsigned metadata."
[ -f "$pubkey" ]     || die "no $PUBKEY_BASENAME in $REPO -- run build/release/gen-test-key.sh + sign.sh"
ls "$REPO"/*.rpm >/dev/null 2>&1 || die "no RPMs in $REPO"

# If gpg is present, actually verify the metadata signature against the exported
# pubkey in a throwaway keyring before trusting these bytes. (On the mac dev box
# gpg may be absent; the client enforces it anyway via repo_gpgcheck=1.)
if command -v gpg >/dev/null 2>&1; then
	tmpgnupg=$(mktemp -d)
	gpg --homedir "$tmpgnupg" --quiet --import "$pubkey" 2>/dev/null \
		|| die "cannot import $PUBKEY_BASENAME"
	gpg --homedir "$tmpgnupg" --quiet --verify "$repomd_sig" "$repomd" 2>/dev/null \
		|| die "repomd.xml.asc does NOT verify against $PUBKEY_BASENAME -- tampered or wrong key"
	echo "snapshot: repo metadata signature OK"
else
	echo "snapshot: gpg absent -- skipping local metadata-sig check (client enforces repo_gpgcheck=1)" >&2
fi

mkdir -p "$SNAP_STORE"
staging=$(mktemp -d "${SNAP_STORE}/.staging.XXXXXX")

# Lay the signed repo under repo/<arch>/ so the media matches the client repo
# def's baseurl (file:///run/media/crosscut/repo/$basearch/). cp -a preserves
# the signed bytes, modes and the whole repodata/ + exported pubkey verbatim.
mkdir -p "$staging/repo"
cp -a "$REPO" "$staging/repo/$ARCH"

# Surface the pubkey at the media root too, for easy client import
# (client installs it to /etc/pki/rpm-gpg/ per the repo def's gpgkey=).
cp -p "$pubkey" "$staging/$PUBKEY_BASENAME"

# Ship the client repo definition INSIDE the media: reuse the sibling signing
# effort's proposal verbatim (enabled=0 -> routine Fedora updates unaffected
# when media absent; skip_if_unavailable=0 -> an explicitly-enabled project
# update FAILS LOUDLY if the media is missing). The client drops it into
# /etc/yum.repos.d/ (a proposed repo-def change -- no shipped file is edited).
cp -p "$(cd "$(dirname "$0")" && pwd)/crosscut-signed.repo.example" \
	"$staging/crosscut-signed.repo"

# Release identity + provenance (stable fields are part of the content digest;
# the wall-clock assembly time is NOT, so re-running on the same signed repo
# yields the same digest).
. "$CROSSCUT_ROOT/build/inputs/target.env"
cat > "$staging/SNAPSHOT" <<EOF
name=crosscut
releasever=$RELEASEVER
arch=$ARCH
mount=$SNAPSHOT_MOUNT
repo_id=$REPO_ID
baseurl=file://$SNAPSHOT_MOUNT/repo/$ARCH/
signed_with=$PUBKEY_BASENAME (TEST KEY -- rehearsal only, DO NOT TRUST)
EOF
date -u +%Y-%m-%dT%H:%M:%SZ > "$staging/ASSEMBLED"

# Content manifest + canonical digest (both excluded from the digest set).
snapshot_manifest "$staging" > "$staging/SHA256SUMS"
digest=$(snapshot_digest "$staging")
echo "$digest" > "$staging/DIGEST"

dest="$SNAP_STORE/$digest"
if [ -d "$dest" ]; then
	echo "snapshot: identical content already assembled -- reusing $dest"
	rm -rf "$staging"
else
	mv "$staging" "$dest"
	chmod -R a-w "$dest" 2>/dev/null || true   # freeze: immutable snapshot
fi
staging=""   # moved or removed -- keep the EXIT trap from touching it

echo
echo "snapshot assembled: $dest"
echo "digest: $digest"
echo
echo "Layout: repo/$ARCH/ (signed) + $PUBKEY_BASENAME + crosscut-signed.repo"
echo "Mount READ-ONLY at $SNAPSHOT_MOUNT on the client (repo at $SNAPSHOT_MOUNT/repo/$ARCH/)."
echo "Rehearse G2 with:"
echo "  build/release/verify-update.sh $dest"
echo "and, once an accepted candidate (make candidate / G1-G5) marks it, select it:"
echo "  make promote DIGEST=$digest"
