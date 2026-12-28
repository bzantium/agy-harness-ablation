#!/usr/bin/env bash
# Temporary host-networking patch of the harbor venv's compose build file (owner-approved, as in
# gemini-harness-bench E5: docs/known_issues.md and docs/method.md there).
#
#   bash bench/tb/netpatch.sh apply|revert|status
#
# Why: a local VPN routes 172.17.0.0/20, which shadows Docker's default bridge, so image builds get
# no DNS and trial containers cannot reach anything. The patch gives the build `network: host` and
# the task container `network_mode: host`; 127.0.0.1 inside a trial then reaches the host's
# rewriting proxy on 127.0.0.1:4100. E5 patched the build only (agy ran on its plan route, the
# other harnesses through a docker0 relay); here the trial container needs host networking too.
#
# Only the file inside the harbor venv (TB_HARBOR_VENV, default /data/agy-harness-ablation/harbor-venv)
# changes. /etc/docker/daemon.json is never touched. The unpatched file is checked against the
# harbor 0.31.0 original before applying, and kept next to the venv as docker-compose-build.yaml.orig.
set -euo pipefail
VENV="${TB_HARBOR_VENV:-/data/agy-harness-ablation/harbor-venv}"
F="$VENV/lib/python3.12/site-packages/harbor/environments/docker/docker-compose-build.yaml"
ORIG="$(dirname "$VENV")/docker-compose-build.yaml.orig"
# sha256 of harbor 0.31.0's docker-compose-build.yaml (identical to gemini-harness-bench's
# .cache/docker-compose-build.yaml.orig)
ORIG_SHA=e363cbb606a6a2b9781b8e7c26fb31a83140536d4d55c4a3cb937e3d176b762f

[ -f "$F" ] || { echo "no harbor compose file at $F (run bench/tb/setup.sh first)" >&2; exit 1; }
patched() { grep -q 'network_mode: host' "$F"; }

case "${1:-status}" in
  apply)
    if patched; then echo "already patched: $F"; exit 0; fi
    sha=$(sha256sum "$F" | cut -d' ' -f1)
    [ "$sha" = "$ORIG_SHA" ] || { echo "unexpected compose file (sha $sha); not patching" >&2; exit 1; }
    cp "$F" "$ORIG"
    cat > "$F" <<'EOF'
# PATCHED by agy-harness-ablation bench/tb/netpatch.sh (host networking; revert with
# `bash bench/tb/netpatch.sh revert`)
services:
  main:
    build:
      context: ${CONTEXT_DIR}
      network: host
    network_mode: host
    pull_policy: build
    command: [ "sh", "-c", "sleep infinity" ]
EOF
    echo "patched: $F" ;;
  revert)
    if ! patched; then echo "not patched: $F"; exit 0; fi
    [ -f "$ORIG" ] || { echo "no backup at $ORIG" >&2; exit 1; }
    [ "$(sha256sum "$ORIG" | cut -d' ' -f1)" = "$ORIG_SHA" ] || { echo "backup $ORIG does not match the original" >&2; exit 1; }
    cp "$ORIG" "$F"
    echo "reverted: $F" ;;
  status)
    if patched; then echo "patched"; else echo "not patched"; fi ;;
  *) echo "usage: $0 apply|revert|status" >&2; exit 2 ;;
esac
