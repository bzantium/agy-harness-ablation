#!/usr/bin/env bash
# Run a list of "EXP REPS [extra args]" blocks in order (one lane: plan or API).
#   RUN_TAG=agy164-2026-12-28 bash scripts/lane.sh "E1 1" "E1b 1"
set -uo pipefail
cd "$(dirname "$0")/.."
for block in "$@"; do
  set -- $block
  exp=$1; reps=$2; shift 2
  echo "== $exp reps $reps $*"
  ~/.local/bin/heavy .venv/bin/python bench/run_exp.py --exp "$exp" --reps "$reps" "$@"
done
