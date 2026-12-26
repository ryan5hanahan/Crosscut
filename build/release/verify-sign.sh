#!/bin/sh
# Gate evidence for G2/G5: prove every binary RPM in out/repo/<ARCH> carries a
# valid signature from the test key and that repomd.xml's detached signature
# verifies. FAIL (exit 1) on ANY unsigned or invalid artifact.
#
# Run inside the builder container (needs rpm + gpg) after sign.sh.
set -eu
. "$(dirname "$0")/env.sh"

fpr=$(test_key_fpr)
[ -n "$fpr" ] || { echo "ERROR: no test key in $GNUPGHOME" >&2; exit 1; }
[ -d "$REPODIR" ] || { echo "ERROR: $REPODIR not found" >&2; exit 1; }
command -v rpm >/dev/null || { echo "ERROR: rpm not found (run inside the builder container)." >&2; exit 1; }

pub="${REPODIR}/${PUBKEY_BASENAME}"
[ -f "$pub" ] || { echo "ERROR: $pub missing (run sign.sh)" >&2; exit 1; }

# rpm --checksig reports a signed RPM as OK only when the signer's pubkey is in
# the rpm keyring. Import it into a throwaway rpmdb under out/ so this check
# never touches the host/system rpmdb.
rpmdb="${CROSSCUT_ROOT}/out/rpmdb-verify"
rm -rf "$rpmdb"; mkdir -p "$rpmdb"
rpm --dbpath "$rpmdb" --import "$pub"

fail=0
found=0
for f in "$REPODIR"/*.rpm; do
	[ -e "$f" ] || break
	case "$f" in *.src.rpm) continue;; esac
	found=1
	out=$(rpm --dbpath "$rpmdb" --checksig -v "$f" 2>&1 || true)
	if printf '%s\n' "$out" | grep -qiE 'NOKEY|NOT OK'; then
		echo "INVALID:  $(basename "$f")"; fail=1
	elif printf '%s\n' "$out" | grep -qiE 'signature.*: *OK'; then
		echo "OK:       $(basename "$f")"
	else
		echo "UNSIGNED: $(basename "$f")"; fail=1
	fi
done
[ "$found" -eq 1 ] || { echo "ERROR: no binary RPMs in $REPODIR" >&2; exit 1; }

# Repo metadata signature (gpg --verify exits nonzero on a bad/absent sig).
repomd="${REPODIR}/repodata/repomd.xml"
if [ -f "${repomd}.asc" ] && gpg --homedir "$GNUPGHOME" --verify "${repomd}.asc" "$repomd" >/dev/null 2>&1; then
	echo "OK:       repodata/repomd.xml.asc"
else
	echo "INVALID:  repodata/repomd.xml.asc"; fail=1
fi

echo
if [ "$fail" -eq 0 ]; then
	echo "GATE PASS: all RPMs signed + repomd.xml signature valid (key ${fpr})."
else
	echo "GATE FAIL: unsigned or invalid artifacts present." >&2
	exit 1
fi
