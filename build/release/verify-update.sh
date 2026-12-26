#!/usr/bin/env bash
# build/release/verify-update.sh -- rehearse the G2 signed-snapshot update on a
# clean client, then prove a TAMPERED snapshot is REJECTED (SPEC §9 G2, §10.1;
# REQUIREMENTS F35/S10). TEST key only.
#
# Nothing is installed on the host: every dnf/rpm action runs in a disposable
# --installroot / throwaway keyring under a tempdir, removed on exit.
#
# Usage: build/release/verify-update.sh [SNAPSHOT_DIR]
#   default = the current selection (out/release/current), else the newest under
#   out/release/snapshots. On a real client, pass the read-only mount path
#   (/var/lib/crosscut/snapshot).
set -euo pipefail
. "$(cd "$(dirname "$0")" && pwd)/snapshot-lib.sh"

need() { command -v "$1" >/dev/null 2>&1; }

snap="${1:-}"
if [ -z "$snap" ]; then
	if [ -L "$CURRENT_LINK" ]; then snap="$REL_ROOT/$(readlink "$CURRENT_LINK")"
	else snap=$(ls -1dt "$SNAP_STORE"/*/ 2>/dev/null | head -1 || true); fi
fi
[ -n "$snap" ] && [ -d "$snap" ] || die "no snapshot to verify (assemble one with snapshot.sh, or pass a path)"
snap=${snap%/}
# Signed repo lives at repo/<arch>/ inside the media. Prefer this host's arch;
# otherwise take the single repo arch present (so the script also works when run
# against a foreign-arch snapshot dir).
repodir="$snap/repo/$ARCH"
[ -d "$repodir" ] || repodir=$(ls -1d "$snap"/repo/*/ 2>/dev/null | head -1 || true)
repodir=${repodir%/}
[ -n "$repodir" ] && [ -d "$repodir" ] || die "no repo/<arch>/ under $snap"
pubkey="$snap/$PUBKEY_BASENAME"; [ -f "$pubkey" ] || pubkey="$repodir/$PUBKEY_BASENAME"
repomd="$repodir/repodata/repomd.xml"
sig="$repodir/repodata/repomd.xml.asc"
echo "verify: snapshot = $snap"
echo "verify: repo     = $repodir"
echo

echo "== A. content digest =="
want=$(cat "$snap/DIGEST" 2>/dev/null || true)
got=$(snapshot_digest "$snap")
[ -n "$want" ] && [ "$want" = "$got" ] \
	&& echo "  OK $got" \
	|| die "  digest mismatch (recorded '$want', recomputed '$got')"
echo

echo "== B. repo metadata signature (G2: verify repo signature) =="
if need gpg; then
	g=$(mktemp -d)
	gpg --homedir "$g" -q --import "$pubkey" 2>/dev/null || die "  cannot import pubkey"
	if gpg --homedir "$g" -q --verify "$sig" "$repomd" 2>/dev/null; then
		echo "  OK repomd.xml verified against $PUBKEY_BASENAME"
	else rm -rf "$g"; die "  repomd signature FAILED"; fi
	rm -rf "$g"
else echo "  SKIP (no gpg here -- client enforces repo_gpgcheck=1)"; fi
echo

echo "== C. package signature (G2: verify a package signature) =="
pkg=$(ls -1 "$repodir"/*.rpm 2>/dev/null | head -1 || true)
[ -n "$pkg" ] || die "  no rpm in snapshot"
if need rpm && need rpmkeys; then
	db=$(mktemp -d)
	rpm --dbpath "$db" --import "$pubkey"
	if rpmkeys --dbpath "$db" -K "$pkg" | grep -q 'signatures OK'; then
		echo "  OK $(basename "$pkg") carries a good signature"
	else
		rpmkeys --dbpath "$db" -K "$pkg" || true
		rm -rf "$db"; die "  package signature FAILED (unsigned or untrusted)"
	fi
	rm -rf "$db"
else echo "  SKIP (no rpm/rpmkeys here -- client enforces gpgcheck=1)"; fi
echo

echo "== D. clean-client dnf wiring (disposable root; host untouched) =="
if need dnf; then
	root=$(mktemp -d); conf=$(mktemp)
	printf '[main]\ngpgcheck=1\nreposdir=/dev/null\n' > "$conf"
	# ONLY the snapshot repo is added here; Fedora resolves via --releasever
	# against stock mirrors. repo_gpgcheck=1 forces dnf to fetch+verify the
	# detached repomd signature -> the repo signature proven end-to-end.
	if dnf -c "$conf" --installroot="$root" --releasever="$RELEASEVER" \
		--repofrompath "$REPO_ID,file://$repodir" \
		--setopt="$REPO_ID".gpgcheck=1 \
		--setopt="$REPO_ID".repo_gpgcheck=1 \
		--setopt="$REPO_ID".gpgkey="file://$pubkey" \
		makecache 2>&1 | tail -3; then
		echo "  OK dnf accepted the signed snapshot metadata"
	else rm -rf "$root" "$conf"; die "  dnf REJECTED the snapshot metadata"; fi
	rm -rf "$root" "$conf"
else echo "  SKIP (no dnf here -- run this step on the Linux client / crosscut-vm)"; fi
echo

echo "== E. tamper is REJECTED (flip one byte) =="
t=$(mktemp -d); cp -a "$snap/." "$t/"; chmod -R u+w "$t"
trepo="$t/repo/$(basename "$repodir")"
victim=$(ls -1 "$trepo"/*.rpm | head -1)
printf '\377' | dd of="$victim" bs=1 seek=100 count=1 conv=notrunc status=none 2>/dev/null
# E1 (no tools needed): the content digest must change.
[ "$(snapshot_digest "$t")" != "$want" ] \
	&& echo "  OK flipped byte changes the content digest" \
	|| { rm -rf "$t"; die "  tamper NOT detected by the digest!"; }
# E2: the tampered package must fail signature verification.
if need rpm && need rpmkeys; then
	db=$(mktemp -d); rpm --dbpath "$db" --import "$t/$PUBKEY_BASENAME" 2>/dev/null || true
	if rpmkeys --dbpath "$db" -K "$victim" 2>/dev/null | grep -q 'signatures OK'; then
		rm -rf "$t" "$db"; die "  tampered rpm still verifies!"
	fi
	echo "  OK tampered rpm fails signature verification"
	rm -rf "$db"
else echo "  (sig-reject check SKIPPED -- no rpm/rpmkeys here)"; fi
# E3: tamper the signed metadata; the repomd signature must fail.
if need gpg; then
	printf '\0' | dd of="$trepo/repodata/repomd.xml" bs=1 seek=50 count=1 conv=notrunc status=none 2>/dev/null
	g=$(mktemp -d); gpg --homedir "$g" -q --import "$t/$PUBKEY_BASENAME" 2>/dev/null
	if gpg --homedir "$g" -q --verify "$trepo/repodata/repomd.xml.asc" "$trepo/repodata/repomd.xml" 2>/dev/null; then
		rm -rf "$t" "$g"; die "  tampered repomd still verifies!"
	fi
	echo "  OK tampered repomd fails the metadata signature"
	rm -rf "$g"
fi
rm -rf "$t"
echo

echo "== F. missing media fails ONLY the project update =="
cat <<EOF
  crosscut-signed.repo ships enabled=0, so routine Fedora updates (sudo dnf
  upgrade) never touch the snapshot and are UNAFFECTED when the media is absent.
  The project update is explicit:
      sudo dnf --enablerepo=$REPO_ID upgrade
  With skip_if_unavailable=0, that command FAILS LOUDLY if nothing is mounted at
  $SNAPSHOT_MOUNT -- failing only the project update, not Fedora.
EOF
if need dnf; then
	root=$(mktemp -d); conf=$(mktemp)
	printf '[main]\ngpgcheck=1\nreposdir=/dev/null\n' > "$conf"
	if dnf -c "$conf" --installroot="$root" --releasever="$RELEASEVER" \
		--repofrompath "$REPO_ID,file://$SNAPSHOT_MOUNT/repo/$ARCH/" \
		--setopt="$REPO_ID".skip_if_unavailable=0 \
		--enablerepo="$REPO_ID" makecache >/dev/null 2>&1; then
		echo "  WARN dnf did not fail on absent media -- check skip_if_unavailable"
	else
		echo "  OK absent snapshot media fails the project-update transaction (Fedora path unaffected)"
	fi
	rm -rf "$root" "$conf"
fi
echo
echo "verify-update: G2 rehearsal complete for $snap"
