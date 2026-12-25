# sliver — DEFERRED

Upstream: https://github.com/BishopFox/sliver (pinned candidate: v1.7.9, 2026-10-25)
License: GPL-3.0

## Blocker

Sliver does not build cleanly from a single vendored source tarball:

1. **Build-time asset download.** Every build target (even `make client`) depends
   on `.downloaded_assets`, which fetches large prebuilt third-party binary blobs
   over the network (cross-compiled implant toolchains, assets embedded into the
   server via `server/assets/fs/...`). These are not produced from the source tree
   and are not in the release tarball, so a clean `go build` does not yield a
   working `sliver-server`.
2. **Protobuf/gRPC codegen toolchain.** The build regenerates `.pb.go` from
   `protobuf/*.proto` and requires `protoc`, `protoc-gen-go` and
   `protoc-gen-go-grpc` on PATH (enforced by the Makefile).
3. **Embedded cross-toolchain.** sliver-server bundles implant build assets for
   multiple OS/arch combinations; packaging these into a single RPM is both a huge
   artifact and a licensing mix that does not fit a from-source RPM.

This is the "network-only / huge vendored asset tree" case the task rules call out.

## Recommended alternative

Ship sliver as the upstream **official release binary** or a **container**:

- Fetch `sliver-server_linux` / `sliver-client_linux` from the pinned GitHub
  release at image-compose time (they are self-contained, assets already embedded),
  install to `%{_bindir}`. This is how upstream intends distribution.
- Or run `ghcr.io`/upstream sliver in a container for the C2 server and ship only
  the thin client binary.

If a true from-source RPM is later required, it needs: `golang`, `protobuf-compiler`,
`golang-google-protobuf` (protoc-gen-go), a protoc-gen-go-grpc build, a network-
enabled mock, and acceptance of a multi-hundred-MB output RPM carrying the embedded
implant assets.
