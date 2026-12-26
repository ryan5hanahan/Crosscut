# crosscut — Fedora-based security workstation. See SPEC.md §2 for the interface.
# Build tools (mock, kiwi, dnf, createrepo_c, rpmbuild, qemu) run inside the
# builder container, never on the host. The host only needs podman + make.

NAME        := crosscut
include build/inputs/target.env

# Container engine: podman on the Apple Silicon laptop, docker (via colima) on
# the Intel x86_64 build host (the x86_64 build host). Auto-detected; override if needed.
CONTAINER_ENGINE ?= $(shell command -v podman >/dev/null 2>&1 && echo podman || echo docker)

# Each host builds its own native arch (x86_64 → the x86_64 build host, aarch64 → this Mac);
# we do not cross-build. HOSTARCH is the mac's arch mapped to Fedora's name.
HOSTARCH      := $(shell uname -m | sed 's/^arm64$$/aarch64/')
ARCH          ?= $(HOSTARCH)
BUILDER_IMAGE ?= $(NAME)-builder:$(RELEASEVER)-$(ARCH)
OUT           := out

# podman wants :z for SELinux relabel of bind mounts; docker/colima does not.
VOLZ          := $(if $(filter podman,$(CONTAINER_ENGINE)),:z,)

# Run a command inside the builder. ISO/repo work needs loop devices
# (--privileged); keep that worker off any host that holds signing keys [S12].
RUN           = $(CONTAINER_ENGINE) run --rm -v $(CURDIR):/src$(VOLZ) -w /src $(BUILDER_IMAGE)
RUN_PRIV      = $(CONTAINER_ENGINE) run --rm --privileged -e MOCK_UNIQUEEXT=$(MOCK_UNIQUEEXT) -v $(CURDIR):/src$(VOLZ) -w /src $(BUILDER_IMAGE)
MOCK_UNIQUEEXT ?=

.DEFAULT_GOAL := help

# Require the engine, and refuse to build an arch on the wrong host (no silent
# cross-build / mislabelled image).
define require-engine
@command -v $(CONTAINER_ENGINE) >/dev/null || { echo "ERROR: $(CONTAINER_ENGINE) not found. Builds need podman (laptop) or docker (the x86_64 build host). See docs/."; exit 1; }
@[ "$(HOSTARCH)" = "$(ARCH)" ] || { echo "ERROR: ARCH=$(ARCH) but this host builds $(HOSTARCH). Build $(ARCH) on a matching host (x86_64 -> the x86_64 build host)."; exit 1; }
endef

# pending: a target whose inputs land in a later task. Fails loudly — an
# advertised target must never silently succeed without its result [T0.1].
define pending
@echo "NOT YET IMPLEMENTED: '$@' lands in task $(1). Nothing was built."; exit 2
endef

.PHONY: help target builder fetch-sources \
        inventory providers spec srpm rpm rpm-parallel repo container iso \
        test test-iso test-lifecycle test-field candidate promote \
        sign verify-sign sbom provenance verify-sbom snapshot verify-update

help: ## List targets, required inputs and local-vs-release behavior
	@echo "crosscut — make targets"
	@echo "  NAME=$(NAME) RELEASEVER=$(RELEASEVER)  ARCH=$(ARCH)  ENGINE=$(CONTAINER_ENGINE)"
	@echo
	@grep -hE '^[a-zA-Z0-9_-]+:.*?## ' $(MAKEFILE_LIST) \
	  | sort | awk -F':.*?## ' '{printf "  \033[1m%-16s\033[0m %s\n", $$1, $$2}'
	@echo
	@echo "Each host builds its native arch: aarch64 here, x86_64 on the x86_64 build host."
	@echo "All build targets run inside '$(BUILDER_IMAGE)' via $(CONTAINER_ENGINE)."
	@echo "'repo' and 'iso' need --privileged (loop devices); run them off any signing host."

target: ## Show the pinned build target(s) [T0.5]
	@echo "NAME=$(NAME) RELEASEVER=$(RELEASEVER)"
	@echo "RELEASE_ARCH=$(RELEASE_ARCH)  LOCAL_ARCH=$(LOCAL_ARCH)  (this run: ARCH=$(ARCH))"
	@echo "ENGINE=$(CONTAINER_ENGINE)  HOSTARCH=$(HOSTARCH)"
	@echo "FEDORA_BASE=$(FEDORA_BASE)"
	@echo "  aarch64 digest: $(if $(FEDORA_BASE_DIGEST_AARCH64),$(FEDORA_BASE_DIGEST_AARCH64),<unpinned — run 'make builder' on this Mac>)"
	@echo "  x86_64  digest: $(if $(FEDORA_BASE_DIGEST_X86_64),$(FEDORA_BASE_DIGEST_X86_64),<unpinned — run 'make builder' on the x86_64 build host>)"

builder: ## Build the pinned Fedora build-environment container for ARCH [T0.2]
	$(require-engine)
	$(CONTAINER_ENGINE) build -t $(BUILDER_IMAGE) \
	  --build-arg FEDORA_BASE=$(FEDORA_BASE) \
	  -f build/Containerfile build/
	@echo
	@echo "Pin the digest: $(CONTAINER_ENGINE) image inspect --format '{{index .RepoDigests 0}}' $(FEDORA_BASE)"
	@echo "then set FEDORA_BASE_DIGEST_$(shell echo $(ARCH) | tr a-z A-Z) in build/inputs/target.env."

inventory: ## Validate tools.tsv mappings and profiles; emit manifests + gaps [TB.0]
	@python3 build/inventory.py tools.tsv --out $(OUT)/inventory

fetch-sources: ## Download all vendored upstream sources at pinned versions+sha256 (inventory/SOURCES.tsv)
	@build/fetch-sources.sh

providers: ## Verify Fedora providers for the catalog against the pinned target [TB.2]
	$(require-engine)
	$(RUN) sh build/verify-providers.sh
	@echo "Wrote inventory/providers.tsv — re-run 'python3 build/merge-inventory.py' to apply."

spec: ## Generate metapackages from the validated inventory and profiles [TC.1]
	$(call pending,TC.1)

srpm: ## Build one SRPM with mock (PKG=<dir under packages/>) [T0.4]
	$(require-engine)
	@test -n "$(PKG)" || { echo "ERROR: set PKG=<dir under packages/>"; exit 2; }
	$(RUN_PRIV) sh build/mock-build.sh srpm $(ARCH) $(RELEASEVER) $(PKG)

rpm: ## Build one package's binary RPM(s) with mock (PKG=<dir under packages/>) [T0.4]
	$(require-engine)
	@test -n "$(PKG)" || { echo "ERROR: set PKG=<dir under packages/>"; exit 2; }
	$(RUN_PRIV) sh build/mock-build.sh rpm $(ARCH) $(RELEASEVER) $(PKG)

rpm-parallel: ## Build several packages' RPMs concurrently then index once (PKGS="a b c" [JOBS=N]) [T0.4]
	$(require-engine)
	@test -n "$(PKGS)" || { echo 'ERROR: set PKGS="pkg1 pkg2 ..."'; exit 2; }
	ARCH=$(ARCH) RELEASEVER=$(RELEASEVER) BUILDER_IMAGE=$(BUILDER_IMAGE) \
	  CONTAINER_ENGINE=$(CONTAINER_ENGINE) \
	  sh build/parallel-build.sh $(if $(JOBS),-j $(JOBS),) $(PKGS)

repo: ## Build project packages and assemble out/repo with createrepo_c [T0.4]
	$(require-engine)
	$(RUN_PRIV) sh build/mock-build.sh repo $(ARCH) $(RELEASEVER)
	@echo "Repo ready: $(OUT)/repo/$(ARCH) ($(OUT)/repo/$(ARCH)/repodata/ from createrepo_c)"

container: ## Compose the top OCI image (CI also composes default) [TF.2]
	$(call pending,TF.2)

iso: ## Compose the live image and record its inputs [TF.1]
	$(call pending,TF.1)

test: ## Test inventory and both container profiles against their manifests [TG.1]
	$(call pending,TG.1)

test-iso: ## Boot guests (BIOS where applicable + UEFI); verify live profile and posture [TG.2]
	$(call pending,TG.2)

test-lifecycle: ## Disposable install, update, recovery and upgrade checks [TF.5]
	$(call pending,TF.5)

test-field: ## Offline, evidence-device and persistence scenarios [TG.6]
	$(call pending,TG.6)

candidate: ## Run the local private pipeline; produce a candidate + gate report [TA.1]
	$(call pending,TA.1)

# --- P4 release engineering (scripts in build/release/; TEST key — real key is an
#     owner/offline action). sign->verify-sign (G2), sbom/provenance->verify-sbom (G5),
#     snapshot->promote->verify-update (G2 local signed update). ---
sign: ## Sign all RPMs in out/repo + the repo metadata with the TEST key [S8,S11,S12]
	@build/release/sign.sh
verify-sign: ## Gate: every RPM signed + repomd signature valid [G2]
	@build/release/verify-sign.sh
sbom: ## Per-artifact SBOMs (CycloneDX) -> out/sbom [G5,S11]
	@build/release/sbom.sh
provenance: ## Per-artifact provenance attestations -> out/provenance [G5]
	@build/release/provenance.sh
verify-sbom: ## Gate: re-derive manifests + verify SBOMs/SOURCES pins/digests [G5]
	@build/release/verify-sbom.sh
snapshot: ## Assemble a signed, mountable local update snapshot [G2,F35]
	@build/release/snapshot.sh
promote: ## Select a verified immutable snapshot locally (DIGEST=…) [TH.3]
	@test -n "$(DIGEST)" || { echo "ERROR: set DIGEST=<snapshot digest> (see out/release/snapshots/)"; exit 2; }
	@sh build/release/promote.sh $(DIGEST)
verify-update: ## Rehearse G2: client consumes the signed snapshot + tamper rejection [G2]
	@build/release/verify-update.sh
