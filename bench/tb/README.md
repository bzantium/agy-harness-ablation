# Terminal-Bench lane (F3, round 2)

agy 1.6.4 on the six Terminal-Bench 4.1.0 tasks of the comparison post (gemini-harness-bench E5),
on the **API route** behind the rewriting proxy (`bench/proxy/rewrite_proxy.py`, 127.0.0.1:4100),
through Harbor 0.31.0 on local Docker. One Harbor job per trial, serialized.

Tasks: html-js-filter, cargo-flight-dispatch, wal-recovery-ordering, session-window-debug,
interleaved-vigenere, mvcc-lsm-compaction. Arms (proxy ablation per trial, default output cap):

| arm | ablation | source |
|---|---|---|
| `api_full` | none (`bench/arms/full.json`) | ARM_DEFS `api_full` without its hooks |
| `api_all_lean` | E2 rewrite (`bench/arms/all_lean.json`) | ARM_DEFS `api_all_lean` without its hooks |
| `api_plain` | recovery turn stripped (`cap8k_plain.json` minus `max_output_tokens`) | E3's `cap8k_plain`, no cap |

## Files

- `agent.py`: Harbor agent `bench.tb.agent:AgyTBAgent`. Uploads the pinned `~/.local/bin/agy` to
  `/opt/aha/bin`, gives each trial a fresh HOME (`/opt/aha/home`) holding only
  `.gemini/antigravity-cli/settings.json` = `{"modelProvider":"gemini"}`, and runs agy with
  `GEMINI_API_KEY` = the proxy's local placeholder and `GOOGLE_GEMINI_BASE_URL=http://127.0.0.1:4100`.
  The real key stays in the host proxy. Same flags as `bench/agy_run.py` (`--model gemini-4-neon-high`,
  `--output-format stream-json`, `--dangerously-skip-permissions`, `--print-timeout 1800s`).
- `run_tb.py`: the CLI (below). Writes the proxy's `.cache/proxy/ablation.json` per trial from the
  host, as `bench/agy_run.py` does, and resets it to `{}` after the trial.
- `netpatch.sh apply|revert|status`: the temporary host-networking patch of the harbor venv's
  `docker-compose-build.yaml` (`build.network: host` and `network_mode: host`). Owner-approved; the
  same file E5 patched, now also with the trial's network mode, so 127.0.0.1 in the container is
  the host. The VPN routes 172.17.0.0/20, which shadows Docker's default bridge. `/etc/docker/daemon.json`
  is never touched. Apply before a block, revert after.
- `setup.sh`: harbor venv at `/data/agy-harness-ablation/harbor-venv`, pinned to the exact package
  set of the E5 venv (`harbor-requirements.txt` is that venv's `uv pip freeze`), the six tasks at
  `/data/agy-harness-ablation/tb4/tasks` (copied from gemini-harness-bench `.cache/src/tb4`, tag
  v4.1.0, commit 4070d6c; else a sparse clone), and `.cache/docker/config.json` = `{}`.

Provenance: `agent.py` is gemini-harness-bench `bench/harbor_agent.py` (GHBAgent, agy branch)
switched to the API route; `run_tb.py` follows `scripts/run_e5.py` (trial loop, arm rotation,
30-minute wall clock, per-run USD cap, "done once a reward exists", cleanup) and `bench/run_exp.py`
(cells, `call_usd`, stream and proxy features, the counted-spend stop). Nothing in
gemini-harness-bench was modified.

## Running

```bash
bash bench/tb/setup.sh                          # once
bash bench/tb/netpatch.sh apply
bash scripts/run_proxy.sh &                     # only if `run_tb.py status` says proxy_up false
.venv/bin/python bench/tb/run_tb.py status      # proxy, patch, counted spend, free space, other agy runs
.venv/bin/python bench/tb/run_tb.py oracle      # zero model cost: reference solutions through the verifiers

# a block: task list x arms x reps (default tag agy164-2026-12-29, counted)
~/.local/bin/heavy .venv/bin/python bench/tb/run_tb.py run \
    --tasks html-js-filter,cargo-flight-dispatch,wal-recovery-ordering,session-window-debug,interleaved-vigenere,mvcc-lsm-compaction \
    --arms api_full,api_all_lean --reps 1-2 [--dry]

bash bench/tb/netpatch.sh revert
.venv/bin/python bench/tb/run_tb.py cleanup     # optional: drop the task images and the build cache
```

Options: `--tag` (or `RUN_TAG`; tags starting `smoke`, `dev` or `probe` are not counted and their
run ids start `smoke-`), `--run-cap` (USD per trial before the agent is killed; default 6 as E5),
`--agent-timeout` (default 1800 s, as E5), `--api-stop` (default 350, or `TB_API_STOP`),
`--min-free-gb` (default 20), `--effort` (default high). Order: per repeat, task by task, arms
rotated by `(task index + rep)`. Existing cells are skipped, so a stopped block resumes.

Guards before every trial: proxy answers; patch applied; no host-side API-route agy run active (one
with GOOGLE_GEMINI_BASE_URL in its env; plan-route runs are allowed, they do not use the proxy; the proxy has
one ablation at a time, so do not run `bench/run_exp.py` API cells at the same time); free space on
`/mnt/c`, Docker's data root and `/data` at least 20 GB; counted API spend (proxy log, run ids
starting `cnt-`, list price, the same rule as `API_STOP` in `bench/run_exp.py`) under 350.

## Parallel workers

`run --worker k --queue` runs worker k (k = 1, 2, 3) next to its siblings:

- **Own proxy.** Worker k starts `scripts/run_proxy.sh` with `PROXY_PORT=410k`,
  `ABLATION_FILE=.cache/proxy/wk/ablation.json` and `PROXY_LOG=.cache/proxy/wk/calls.jsonl`, unless
  one already answers there, and stops it on exit. The key passes only to that proxy process. The
  trial's `GOOGLE_GEMINI_BASE_URL` is `http://127.0.0.1:410k` (`AHA_CONTAINER_PROXY`, read by
  `agent.py`).
- **Attribution.** A worker writes only its own ablation file, reads its run's calls only from its
  own log, and copies them from there into the run folder. `tests/test_proxy_parallel.py` checks
  that two proxies serving at the same time each rewrite by their own file and log only their own
  run id.
- **Queue.** Workers claim whole tasks (`.cache/tb_claims/<tag>/<task>/`, an atomic mkdir holding
  the worker's pid; the claim of a dead pid is taken over), run that task's trials in plan order,
  release it, and claim the next one. They exit when no trials are left.
- **Names.** Each trial has its own run id, Harbor job (`harbor-jobs/<tag>/<run_id>`), trial
  (`<task>__<random>`, which is also the compose project and so the container prefix), run folder
  and log. The run cap and the memory sampling address only the trial's own containers.
- **Guards.** The spend guard sums every proxy log (`.cache/proxy/calls.jsonl` and
  `.cache/proxy/w*/calls.jsonl`, run ids `cnt-`). The host check refuses only while a host agy
  points at the main proxy on :4100 (a `run_exp.py` API cell). Sibling workers' agy runs in
  containers and is not matched.
- **Memory.** Harbor enforces each task's `memory_mb` as a container limit (4 GB, html-js-filter
  8 GB). Containers sit in Docker's cgroup, not in `heavy.slice`; `heavy` covers the Harbor client and
  the proxy. Every worker waits while MemAvailable is under `--mem-wait-mb` (3072). Workers numbered
  above `--keep-workers` (2) stop when it falls under `--mem-floor-mb` (2048), returning their task to
  the queue. Each cell records `mem_peak_mb` (docker stats, sampled every 15 s) and `worker`.

`--arm-reps "api_full:1-3,api_all_lean:1"` gives each arm its own repeats.
`.cache/tb_parallel.sh` (not in git) is the detached launcher used for the round 2 block:

```bash
setsid nohup bash .cache/tb_parallel.sh >/dev/null 2>&1 &   # logs: .cache/logs/tb_w{k}.log, tb_parallel.log
```

The launcher waits for the main lane to go idle, applies the netpatch once, starts the workers 90 s
apart under `heavy`, and reverts the netpatch after the last worker exits. It then writes an
"all done" line.

## Outputs

- Cell: `results/raw/$RUN_TAG/X1__tb_<task>__<arm>__r<rep>.json`, written by `harness.save` (so it
  has `_run` and `_meta`). Top level: `exp` (X1), `task` (`tb_<task>`), `arm`, `rep`, `pass` (the
  verifier reward, 0.0 or 1.0), `score` (same), `usd` and `calls` (proxy log, list price), `wall_s`
  (agy's wall time inside the container), `harbor_wall_s`, `rc`, `run_cap_hit`, `run_id`,
  `events` (natural loop events: `cutoff`, `safety`, `empty`, `http_error`, `other_finish`,
  `recovery_turns_sent`, `plain_resend_stripped`), `stream` (steps, tools, subagent calls, status,
  usage, first-step input, errors, `usd_eq`), `proxy` (per-call finish, status, input, thoughts,
  output, applied rewrites, `event_detail`), `harbor` (job, trial, task checksum, exception, phase
  timings). Home paths are written as `~`.
- A trial with no reward (image build failure, Harbor error) writes
  `results/raw/$RUN_TAG/failed/<name>-<ts>.json` (`failed: true`, which `summary.py` skips) and no
  cell; the next call reruns it. Check its `usd` before rerunning.
- Run folder: `~/.cache/aha-runs/<run_id>/` with `stream.jsonl`, `stderr.txt`, `calls.jsonl`,
  `run.json`, `rc`, `t0`, `t1`, `aha_meta.json`, `harbor_result.json`, `harbor_trial.log` and
  `verifier/`. `run_id` = `cnt-X1-tb_<task>-<arm>-r<rep>-<unix ts>`.
- Harbor jobs and logs: `/data/agy-harness-ablation/harbor-jobs/<tag>/<run_id>/`,
  `/data/agy-harness-ablation/logs/<run_id>.log`.
- Oracle: `results/raw/<tag>/oracle__tb_<task>.json` (no `exp` in `_run`, so `summary.py` skips it).

## No hooks on Terminal-Bench

The COMMON hook (`deny_command_regex` in `bench/experiments.py`: no browsers, no `pip install`, no
`uv pip/add/venv`) exists for the F1 tasks, where every arm must use the same preinstalled Python.
Terminal-Bench tasks may legitimately install packages (their instructions and E5 allowed it), so
TB trials run with **no hooks at all**; the cells record `"hooks": null` in `_run`. This also
matches E5, where agy ran with no hooks.

## Integration notes for the main session

- `bench/experiments.py`: X1 cells here use `exp` "X1" and arms `api_full` / `api_all_lean` /
  `api_plain`. If ARM_DEFS gains an `api_plain` entry or an `X1`/`X2` entry, keep TB's ablations
  in step with `ARMS` in `run_tb.py` (it reads `bench/arms/*.json` directly and never imports
  `experiments.py` or `run_exp.py`).
- `analysis/summary.py` `cells()`: TB cells have no `checkpoints`, so today they fall into the F1
  branch and get `kind` "page". Add a branch for `task.startswith("tb_")` (kind "tb"; `score` =
  `pass`; `usd` = `proxy.usd`; `finish` = `proxy.finish`; events from `events`).
- `analysis/why.py`: `--extract` globs `cnt-*` in `~/.cache/aha-runs`, so TB runs are picked up;
  its run-name regex `cnt-(E\w+?)-...` expects an `E` experiment id, so `X1` needs `[EX]` there.
- Spend: TB calls are counted in the same `cnt-` total as `run_exp.py`'s `API_STOP` (default 230
  there, 350 here). Smoke runs (`smoke-` ids) are not counted by either.
- Serialization: `run_tb.py` refuses to start a trial while a host-side agy (`~/.local/bin/agy -p`)
  runs; `run_exp.py` does not check for TB trials, so do not start an API lane block while a TB
  block runs.
- Docker's image store stays on `/var/lib/docker` (the root vhdx on C:). Harbor removes each
  trial's built image (`down --rmi local`); the build cache stays until `run_tb.py cleanup`.
