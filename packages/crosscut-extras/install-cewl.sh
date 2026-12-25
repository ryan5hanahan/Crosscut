#!/bin/bash
# CeWL is not a gem (git-only), so fetch the pinned release tarball, VERIFY its
# SHA256, bundle-install its Gemfile, and drop a /usr/local/bin/cewl wrapper.
# Run as root by crosscut-extras (METHOD=script). Env: INSTALL_DIR, CEWL_URL, CEWL_SHA256.
set -euo pipefail
INSTALL_DIR="${INSTALL_DIR:-/opt/cewl}"
URL="${CEWL_URL:?CEWL_URL required}"
WANT="${CEWL_SHA256:?CEWL_SHA256 required}"

echo ">> Installing CeWL (ruby toolchain + bundle)…"
dnf install -y ruby ruby-devel gcc gcc-c++ make redhat-rpm-config \
	zlib-devel libxml2-devel libxslt-devel perl-Image-ExifTool

tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
curl -fsSL -o "$tmp/cewl.tgz" "$URL"
got=$(sha256sum "$tmp/cewl.tgz" | awk '{print $1}')
[ "$got" = "$WANT" ] || { echo "SHA256 MISMATCH — want $WANT got $got; aborting" >&2; exit 1; }

rm -rf "$INSTALL_DIR"; mkdir -p "$INSTALL_DIR"
tar -xf "$tmp/cewl.tgz" -C "$INSTALL_DIR" --strip-components=1
cd "$INSTALL_DIR"
gem install bundler
bundle config set --local path vendor/bundle
bundle install

cat > /usr/local/bin/cewl <<EOF
#!/bin/sh
cd "${INSTALL_DIR}" && exec bundle exec ruby cewl.rb "\$@"
EOF
chmod 0755 /usr/local/bin/cewl
echo ">> CeWL installed to /usr/local/bin/cewl. Run 'cewl -h'."
