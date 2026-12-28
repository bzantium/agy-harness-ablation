#!/usr/bin/env bash
# One-time setup for the Terminal-Bench lane (bench/tb/README.md). Idempotent.
#   bash bench/tb/setup.sh
# - harbor 0.31.0 venv at $TB_DATA/harbor-venv, pinned to the exact package set of
#   gemini-harness-bench's .cache/harbor-venv (bench/tb/harbor-requirements.txt is its `uv pip freeze`)
# - the six Terminal-Bench 4.1.0 tasks at $TB_DATA/tb4/tasks: copied from gemini-harness-bench's
#   .cache/src/tb4 if it is there, else a sparse clone of tag v4.1.0 (commit 4070d6c)
# - an empty Docker client config at .cache/docker/config.json (the user's ~/.docker/config.json
#   names a credsStore that is not installed)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
DATA="${TB_DATA:-/data/agy-harness-ablation}"
TASKS="html-js-filter cargo-flight-dispatch wal-recovery-ordering session-window-debug interleaved-vigenere mvcc-lsm-compaction"
GHB="${GHB_ROOT:-$HOME/project/gemini-harness-bench}"
mkdir -p "$DATA" "$ROOT/.cache/docker"
[ -f "$ROOT/.cache/docker/config.json" ] || echo '{}' > "$ROOT/.cache/docker/config.json"

if [ ! -x "$DATA/harbor-venv/bin/harbor" ]; then
  UV_CACHE_DIR="$DATA/uv-cache" uv venv -q --python 3.12 "$DATA/harbor-venv"
fi
UV_CACHE_DIR="$DATA/uv-cache" uv pip sync -q --python "$DATA/harbor-venv/bin/python" "$ROOT/bench/tb/harbor-requirements.txt"

mkdir -p "$DATA/tb4/tasks"
for t in $TASKS; do
  [ -d "$DATA/tb4/tasks/$t" ] && continue
  if [ -d "$GHB/.cache/src/tb4/tasks/$t" ]; then
    cp -r "$GHB/.cache/src/tb4/tasks/$t" "$DATA/tb4/tasks/"
  else
    if [ ! -d "$DATA/tb4-clone" ]; then
      git clone -q --filter=blob:limit=2m --sparse --branch v4.1.0 \
        https://github.com/harbor-framework/terminal-bench "$DATA/tb4-clone"
      git -C "$DATA/tb4-clone" sparse-checkout set tasks
    fi
    cp -r "$DATA/tb4-clone/tasks/$t" "$DATA/tb4/tasks/"
  fi
done
echo "harbor $("$DATA/harbor-venv/bin/python" -c 'import importlib.metadata as m; print(m.version("harbor"))'), tasks in $DATA/tb4/tasks: $(ls "$DATA/tb4/tasks" | tr '\n' ' ')"
