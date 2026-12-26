#!/bin/sh
# Sign the repo built into out/repo/<ARCH> with the TEST key, in SPEC §10 step 2
# order: sign RPMs first, regenerate metadata from the signed bytes, then sign
# the metadata. TEST KEY ONLY (see env.sh / gen-test-key.sh).
#
# Must run inside the builder container (needs rpm + createrepo_c). Run AFTER
# `make repo`. On a real release the owner runs the equivalent with the real
# offline key on an isolated signer; this script rehearses that flow [S5/S12].
set -eu
. "$(dirname "$0")/env.sh"

fpr=$(test_key_fpr)
[ -n "$fpr" ] || { echo "ERROR: no test key. Run build/release/gen-test-key.sh first." >&2; exit 1; }
[ -d "$REPODIR" ] || { echo "ERROR: $REPODIR not found. Run 'make repo' first." >&2; exit 1; }
command -v rpm >/dev/null          || { echo "ERROR: rpm not found (run inside the builder container)." >&2; exit 1; }
command -v createrepo_c >/dev/null || { echo "ERROR: createrepo_c not found (run inside the builder container)." >&2; exit 1; }

# Binary RPMs only (the repo dir is flat; SRPMs live elsewhere, but guard anyway).
set --
for f in "$REPODIR"/*.rpm; do
	[ -e "$f" ] || break
	case "$f" in *.src.rpm) continue;; esac
	set -- "$@" "$f"
done
[ "$#" -gt 0 ] || { echo "ERROR: no binary RPMs in $REPODIR" >&2; exit 1; }

# rpm --addsign needs rpmsign (rpm-sign pkg); the builder doesn't ship it. Install
# on demand (we're in the builder container with dnf) so signing is reproducible.
command -v rpmsign >/dev/null 2>&1 || dnf install -y rpm-sign >/dev/null 2>&1 || true

# 1. Sign every binary RPM. _gpg_name selects the key; rpm invokes gpg with
#    GNUPGHOME from the environment (exported by env.sh). The test key has no
#    passphrase, so --addsign is non-interactive -- no ~/.rpmmacros needed.
echo "1/3 Signing $# RPM(s) with ${fpr} ..."
rpm --define "_gpg_name ${fpr}" --addsign "$@"

# 2. Regenerate repo metadata from the now-signed RPM bytes (full re-index:
#    signing changed every RPM's bytes, so checksums must be recomputed).
echo "2/3 Re-indexing ${REPODIR} ..."
createrepo_c "$REPODIR"

# 3. Detach-sign repomd.xml -> repomd.xml.asc (armored).
repomd="${REPODIR}/repodata/repomd.xml"
[ -f "$repomd" ] || { echo "ERROR: $repomd missing after createrepo_c" >&2; exit 1; }
echo "3/3 Signing ${repomd} ..."
rm -f "${repomd}.asc"
gpg --homedir "$GNUPGHOME" --local-user "$fpr" --detach-sign --armor "$repomd"

# Export the test pubkey into the repo for client import / bootstrap trust.
gpg --homedir "$GNUPGHOME" --armor --export "$fpr" > "${REPODIR}/${PUBKEY_BASENAME}"

echo
echo "Signed TEST repo ready: ${REPODIR}"
echo "  metadata signature:   ${repomd}.asc"
echo "  public key:           ${REPODIR}/${PUBKEY_BASENAME}"
echo "Verify with: build/release/verify-sign.sh"
