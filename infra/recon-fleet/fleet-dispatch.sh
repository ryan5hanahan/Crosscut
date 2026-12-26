#!/usr/bin/env bash
# fleet-dispatch.sh — split a target list across the recon fleet and collect results.
#
#   ./fleet-dispatch.sh <targets-file> <remote-command-template>
#
# Reads the fleet IPs from `terraform output -json fleet_ips`, splits the targets
# file into one nearly-equal chunk per node, scp's each chunk to that node as
# /home/recon/targets.txt, runs the remote command on every node in parallel, and
# writes each node's stdout to ./fleet-results/<ip>.out.
#
# The remote command operates on targets.txt in recon's home, e.g.:
#   ./fleet-dispatch.sh targets.txt 'httpx -l targets.txt -silent'
#   ./fleet-dispatch.sh targets.txt 'nuclei -l targets.txt'
#
# AUTHORIZED USE ONLY: run this only against targets you are permitted to test.
# Respect every program's scope and rate limits — the fleet multiplies your
# request rate by the number of nodes. Idempotent: re-running overwrites the
# per-node targets and result files.
set -euo pipefail

if [ "$#" -ne 2 ]; then
  echo "usage: $0 <targets-file> <remote-command-template>" >&2
  exit 1
fi

TARGETS="$1"
REMOTE_CMD="$2"
SSH_USER="recon"
SSH_OPTS=(-o StrictHostKeyChecking=accept-new)

if [ ! -f "$TARGETS" ]; then
  echo "error: targets file not found: $TARGETS" >&2
  exit 1
fi

# Fleet IPs from terraform state.
mapfile -t IPS < <(terraform output -json fleet_ips | jq -r '.[]')
N="${#IPS[@]}"
if [ "$N" -eq 0 ]; then
  echo "error: no fleet IPs (run 'terraform apply' first)" >&2
  exit 1
fi

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
mkdir -p fleet-results

# Split into N nearly-equal chunks without breaking lines (chunk_00, chunk_01, ...).
split -n "l/$N" -d -a 3 "$TARGETS" "$WORK/chunk_"

pids=()
for i in "${!IPS[@]}"; do
  ip="${IPS[$i]}"
  chunk="$(printf '%s/chunk_%03d' "$WORK" "$i")"
  [ -f "$chunk" ] || : > "$chunk" # node gets an empty list if targets < nodes
  (
    scp "${SSH_OPTS[@]}" "$chunk" "$SSH_USER@$ip:/home/recon/targets.txt"
    ssh "${SSH_OPTS[@]}" "$SSH_USER@$ip" "$REMOTE_CMD"
  ) > "fleet-results/$ip.out" 2> "fleet-results/$ip.err" &
  pids+=("$!")
done

# Wait for every node; report any that failed but keep the rest.
rc=0
for i in "${!pids[@]}"; do
  if ! wait "${pids[$i]}"; then
    echo "warn: node ${IPS[$i]} failed (see fleet-results/${IPS[$i]}.err)" >&2
    rc=1
  fi
done

echo "done. results in ./fleet-results/ (one <ip>.out per node)"
exit "$rc"
