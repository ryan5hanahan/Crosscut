#!/bin/sh
# Shared settings for the crosscut TEST signing pipeline (build/release/*).
#
# TEST KEY ONLY. The REAL crosscut release key is generated and held by the
# owner OFFLINE under isolated-signer policy; no build job -- including these
# scripts -- ever produces or holds it (SPEC §10 step 2, REQUIREMENTS S12,
# WORKPLAN TH.5). Everything here exists purely to rehearse the sign + verify
# gates (G2/G5) with a throwaway key [SPEC §9 G2, REQUIREMENTS S5/S12].
#
# Sourced by gen-test-key.sh / sign.sh / verify-sign.sh. `set -eu` is inherited
# by the caller on purpose.
set -eu

# Repo root = two levels up from build/release/. $0 is the sourcing script.
: "${CROSSCUT_ROOT:=$(cd "$(dirname "$0")/../.." && pwd)}"

# Arch: match the Makefile mapping (arm64 -> aarch64). Override with ARCH=.
: "${ARCH:=$(uname -m | sed 's/^arm64$/aarch64/')}"

# Gitignored keyring under out/ -- never in the repo tree (/out/ is .gitignored).
: "${CROSSCUT_KEYRING:=${CROSSCUT_ROOT}/out/keyring}"
export GNUPGHOME="${CROSSCUT_KEYRING}"

REPODIR="${CROSSCUT_ROOT}/out/repo/${ARCH}"

TEST_KEY_NAME="crosscut TEST (DO NOT TRUST)"
TEST_KEY_EMAIL="noreply@crosscut.invalid"
TEST_KEY_UID="${TEST_KEY_NAME} <${TEST_KEY_EMAIL}>"
# Pubkey filename exported into the repo (parallels the shipped
# RPM-GPG-KEY-crosscut, but clearly marked -test so it is never confused with
# the real release key).
PUBKEY_BASENAME="RPM-GPG-KEY-crosscut-test"

# Fingerprint of the test key in the keyring, or empty if absent.
test_key_fpr() {
	[ -d "$GNUPGHOME" ] || return 0
	gpg --homedir "$GNUPGHOME" --list-keys --with-colons "$TEST_KEY_EMAIL" 2>/dev/null \
		| awk -F: '/^fpr:/ {print $10; exit}'
}
