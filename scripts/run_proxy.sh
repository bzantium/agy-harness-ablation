#!/usr/bin/env bash
# Start the rewriting proxy on 127.0.0.1:${PROXY_PORT:-4100}. The Gemini key is loaded from
# ~/.zshrc into this process only; it is never written to a file, a log or an agent's env.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
[ -n "${GEMINI_API_KEY:-}" ] || eval "$(grep -E '^export GEMINI_API_KEY=' ~/.zshrc)"  # env first, else the shell rc
export PROXY_LOCAL_KEY="${PROXY_LOCAL_KEY:-sk-local-agy}"
mkdir -p "$ROOT/.cache/proxy"
exec "$ROOT/.venv/bin/python" "$ROOT/bench/proxy/rewrite_proxy.py" >>"$ROOT/.cache/proxy/proxy.log" 2>&1
