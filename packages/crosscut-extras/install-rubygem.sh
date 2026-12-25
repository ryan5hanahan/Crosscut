#!/bin/bash
# Install a Ruby gem tool system-wide for crosscut-extras (METHOD=script). Pulls the
# Ruby build toolchain + any tool-specific deps (RUBY_DEPS), then
# `gem install <GEM_NAME> -v <GEM_VERSION>`. On Fedora, a root gem install puts the
# executable in /usr/local/bin (on PATH). Run as root by the fetcher.
# Env in: GEM_NAME, GEM_VERSION, RUBY_DEPS (optional, space-separated dnf pkgs).
set -euo pipefail
GEM_NAME="${GEM_NAME:?GEM_NAME required}"
GEM_VERSION="${GEM_VERSION:?GEM_VERSION required}"

echo ">> Installing Ruby gem ${GEM_NAME} ${GEM_VERSION} (toolchain + native extensions)…"
# shellcheck disable=SC2086
dnf install -y ruby ruby-devel gcc gcc-c++ make redhat-rpm-config ${RUBY_DEPS:-}
gem install "${GEM_NAME}" -v "${GEM_VERSION}"
echo ">> ${GEM_NAME} ${GEM_VERSION} installed (executable in /usr/local/bin)."
