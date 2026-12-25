# crosscut-stack recipe contract

Each IR/SIEM stack lives in `stacks/<id>/` and is driven by `crosscut-stack`
(a rootless **podman-compose** launcher). A stack = exactly two files:

## `compose.yaml`
A podman-compose-compatible Compose file for a **single-node** deployment.
- **Pin every image to a specific version tag** (never `:latest`). Record the
  tag you pinned and the date in a top `# comment`.
- **Rootless-podman friendly**: no `privileged:` unless unavoidable; publish the
  web UI on the host port named in `stack.meta` `PORT`. Rootless can bind any
  port >=1024 and (on modern Fedora) low ports too, but prefer the upstream
  default UI port.
- Use **named volumes** (podman-managed) for persistence, not host binds into
  system paths. The project name is set by the launcher (`-p crosscut-<id>`).
- For ad-hoc onsite use, prefer the **simplest working auth** (e.g. Elastic:
  `xpack.security.enabled=false`); if the stack forces auth, set a known default
  and report it via `CREDS`.
- It must pass `podman-compose -f compose.yaml config` (parse/validate) cleanly.
  You do NOT need to fully bring the stack up (images are multi-GB); parse-valid
  + correct pinned tags + correct ports is the bar. Say explicitly that you did
  not do a full bring-up.

## `stack.meta`  (shell `KEY=VALUE`, sourced — no logic)
```
PORT=5601              # host port the web UI listens on
URL_PATH=              # path after host:port (usually empty)
SCHEME=http            # http or https (Wazuh dashboard is https)
NEEDS_MAP_COUNT=yes    # yes if any Elasticsearch/OpenSearch node (launcher raises vm.max_map_count via sudo)
MIN_RAM_GB=4           # realistic minimum; launcher warns if host has less
CREDS="admin / admin"  # default login to print, or "" if none
BLURB="Elastic (ELK)"  # human name
```

The launcher handles: RAM warning, `vm.max_map_count` (when NEEDS_MAP_COUNT=yes),
`up -d`, waiting on `PORT`, printing `CREDS`, and opening `SCHEME://localhost:PORT/URL_PATH`.
Keep all stack-specific knowledge in these two files.
