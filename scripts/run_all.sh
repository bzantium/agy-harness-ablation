#!/usr/bin/env bash
# Every counted run for one run tag, then the tables. Needs agy 1.6.4 signed in (plan route), the
# rewriting proxy running (scripts/run_proxy.sh, API route), and the data (scripts/setup_data.sh).
#   RUN_TAG=agy164-<date> bash scripts/run_all.sh
# Plan-route and API-route experiments run in two lanes at once; within a lane runs are serial.
set -euo pipefail
cd "$(dirname "$0")/.."
: "${RUN_TAG:?set RUN_TAG, e.g. agy164-<date>}"
export RUN_TAG
bash scripts/lane.sh "E1 1-3" "E1b 1" "E7 1-2" > "results/raw/lane_plan_$RUN_TAG.log" 2>&1 &
bash scripts/lane.sh "E4 1" "E2 1-3" "E3 1-3" > "results/raw/lane_api_$RUN_TAG.log" 2>&1 &
wait
uv run python analysis/summary.py "results/raw/$RUN_TAG"
uv run python analysis/why.py --extract
uv run python analysis/plots.py
