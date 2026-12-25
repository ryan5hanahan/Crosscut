#!/bin/bash
# Native Metasploit source install for aarch64 — Rapid7 ships no ARM64 package,
# container, or binary, so build from source (the way Kali's ARM images do).
# Run as root by crosscut-extras (METHOD=script). Env in: INSTALL_DIR, MSF_COMMIT,
# RUBY_VERSION, INSTALLED_BIN. Idempotent: re-running updates to the pinned commit.
#
# Why a private Ruby: Fedora's system Ruby (4.0) cannot build MSF's pinned gems
# (e.g. stringio 3.1.1); MSF targets Ruby 3.4.x. ruby-build compiles that into a
# dedicated prefix so the system Ruby is untouched.
set -euo pipefail

INSTALL_DIR="${INSTALL_DIR:-/opt/metasploit-framework}"
MSF_COMMIT="${MSF_COMMIT:?MSF_COMMIT required}"
RUBY_VERSION="${RUBY_VERSION:-3.4.13}"
RUBY_PREFIX=/opt/metasploit-ruby

echo ">> Metasploit native build (aarch64): compiles Ruby ${RUBY_VERSION} + ~250 gems."
echo ">> One-time, 15-20 min. Pinned to commit ${MSF_COMMIT}."

echo ">> [1/4] build dependencies…"
dnf install -y ruby-build git gcc gcc-c++ make bzip2 \
	openssl-devel libyaml-devel libffi-devel readline-devel zlib-devel \
	gdbm-devel ncurses-devel autoconf libpcap-devel libpq-devel sqlite-devel \
	redhat-rpm-config postgresql

echo ">> [2/4] Ruby ${RUBY_VERSION} (ruby-build -> ${RUBY_PREFIX})…"
[ -x "$RUBY_PREFIX/bin/ruby" ] || ruby-build "$RUBY_VERSION" "$RUBY_PREFIX"
export PATH="$RUBY_PREFIX/bin:$PATH"
ruby --version

echo ">> [3/4] fetch Metasploit @ ${MSF_COMMIT}…"
if [ ! -d "$INSTALL_DIR/.git" ]; then
	rm -rf "$INSTALL_DIR"
	git init -q "$INSTALL_DIR"
	git -C "$INSTALL_DIR" remote add origin https://github.com/rapid7/metasploit-framework
fi
git -C "$INSTALL_DIR" fetch --depth 1 origin "$MSF_COMMIT"
git -C "$INSTALL_DIR" checkout -q FETCH_HEAD

echo ">> [4/4] bundle install (native gems; the slow part)…"
cd "$INSTALL_DIR"
gem install -N bundler
bundle config set --local without "development test coverage"
bundle install --jobs "$(nproc 2>/dev/null || echo 4)"

# Wrappers on PATH that use the private Ruby + the MSF checkout.
for b in msfconsole msfvenom msfdb msfrpc msfrpcd msfupdate; do
	[ -f "$INSTALL_DIR/$b" ] || continue
	cat > "/usr/local/bin/$b" <<EOF
#!/bin/sh
export PATH="${RUBY_PREFIX}/bin:\$PATH"
exec "${INSTALL_DIR}/$b" "\$@"
EOF
	chmod 0755 "/usr/local/bin/$b"
done

echo ">> Metasploit installed (native aarch64). Run: msfconsole   (DB: msfdb init)"
