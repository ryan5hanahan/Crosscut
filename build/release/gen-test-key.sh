#!/bin/sh
# Generate a clearly-labelled TEST GPG signing key for rehearsing the release
# signing pipeline. TEST ONLY -- never a real release key.
#
# The REAL crosscut release key is generated and held by the OWNER, OFFLINE,
# under isolated-signer policy (SPEC §10 step 2, REQUIREMENTS S12). It is NOT
# produced by any build job, including this script. This key exists only so the
# sign + verify gates (G2/G5) can be rehearsed end to end [REQUIREMENTS S5/S12].
#
# The test key is UNPROTECTED (no passphrase) so rehearsal signing is
# non-interactive. The real key is passphrase/hardware protected and the owner
# signs with it manually offline -- the two never share this property.
#
# Idempotent: if the test key already exists in the keyring, it is reused.
# Prints the fingerprint and the exported public-key path.
set -eu
. "$(dirname "$0")/env.sh"

mkdir -p "$GNUPGHOME"
chmod 700 "$GNUPGHOME"

fpr=$(test_key_fpr)
if [ -z "$fpr" ]; then
	echo "Generating crosscut TEST signing key in $GNUPGHOME ..."
	# RSA-4096 sign-only: boringly compatible with every rpm/dnf PGP backend
	# (avoids EdDSA edge cases). No encrypt subkey -- signing needs none.
	gpg --homedir "$GNUPGHOME" --batch --gen-key <<EOF
%no-protection
Key-Type: RSA
Key-Length: 4096
Key-Usage: sign
Name-Real: ${TEST_KEY_NAME}
Name-Email: ${TEST_KEY_EMAIL}
Expire-Date: 0
%commit
EOF
	fpr=$(test_key_fpr)
else
	echo "Test key already present; reusing."
fi

[ -n "$fpr" ] || { echo "ERROR: key generation failed" >&2; exit 1; }

# Export the ASCII-armored public key next to the keyring for import into test
# clients / rpmdb (verify-sign.sh and the proposed signed repo def consume it).
pub="${GNUPGHOME}/${PUBKEY_BASENAME}"
gpg --homedir "$GNUPGHOME" --armor --export "$fpr" > "$pub"

echo
echo "Test key UID:         ${TEST_KEY_UID}"
echo "Test key fingerprint: ${fpr}"
echo "Public key exported:  ${pub}"
echo
echo "REMINDER: test key only. The real release key is an owner/offline action."
