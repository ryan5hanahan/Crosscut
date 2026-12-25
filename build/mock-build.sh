#!/bin/sh
# Build packages with mock inside the builder container, then index the repo.
# Invoked by the Makefile via RUN_PRIV (podman run --privileged ... -w /src).
#
# mock refuses to run as root, so the real work runs as the image's non-root
# 'builder' user (group mock). Results live under /src/out, which is the host
# bind mount, so SRPMs, build logs and RPMs land on the host [SPEC §6].
#
# Usage: mock-build.sh {srpm|rpm|repo} ARCH RELEASEVER [PKG]
set -eu

mode=$1; arch=$2; rel=$3; pkg=${4:-}
cfg="fedora-${rel}-${arch}"
out="/src/out"
srpmdir="${out}/srpm"
chaindir="${out}/chain/${arch}"
repodir="${out}/repo/${arch}"

mkdir -p "$out"
chown -R builder:mock "$out"

# mock in a container needs --privileged (from RUN_PRIV) plus simple isolation
# and network to fetch the clean chroot the first time.
# MOCK_UNIQUEEXT isolates the chroot so parallel builds (different buckets) don't
# collide on the shared per-config root. Empty => the default shared root.
run_mock() { runuser -u builder -- mock -r "$cfg" ${MOCK_UNIQUEEXT:+--uniqueext="$MOCK_UNIQUEEXT"} --isolation=simple --enable-network "$@"; }

specof() { ls "/src/packages/$1"/*.spec; }   # exactly one .spec per package dir

build_srpm() { # <pkgdir>
	p=$1; d="${srpmdir}/${p}"
	mkdir -p "$d"; chown -R builder:mock "$d"
	run_mock --resultdir="$d" --buildsrpm \
		--spec "$(specof "$p")" --sources "/src/packages/${p}/"
}

case "$mode" in
srpm)
	build_srpm "$pkg"
	;;
rpm)
	build_srpm "$pkg"
	mkdir -p "$repodir"; chown -R builder:mock "$repodir"
	run_mock --resultdir="$repodir" --rebuild "${srpmdir}/${pkg}"/*.src.rpm
	;;
repo)
	mkdir -p "$chaindir"; chown -R builder:mock "$out"
	srpms=""
	for d in /src/packages/*/; do
		p=$(basename "$d")
		ls "$d"/*.spec >/dev/null 2>&1 || continue
		build_srpm "$p"
		srpms="$srpms ${srpmdir}/${p}/"*.src.rpm
	done
	[ -n "$srpms" ] || { echo "no packages with a .spec under packages/" >&2; exit 1; }
	# mock --chain builds deps first by retrying until the chain resolves, so
	# lib lands before tool regardless of the order the dirs are listed in.
	run_mock --chain --localrepo "$chaindir" $srpms
	# Collect the binary RPMs (not SRPMs) into the arch repo and index it.
	mkdir -p "$repodir"; chown -R builder:mock "$repodir"
	find "${chaindir}/results" -name '*.rpm' ! -name '*.src.rpm' -exec cp -f {} "$repodir/" \;
	runuser -u builder -- createrepo_c "$repodir"
	;;
*)
	echo "unknown mode: $mode" >&2; exit 2
	;;
esac
