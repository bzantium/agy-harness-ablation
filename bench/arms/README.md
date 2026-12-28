# Arms

Each file is the ablation the proxy applies to every request of a run (parent and subagents). The
runner adds `run_id`, and for `feedback_blind` the `keep_sha256` of the task's target files.
`full` sends agy's requests unchanged (tests/test_rewrite.py checks the identity). The all-lean
system prompt keeps identity, guidelines, work_efficiently, communication_style and
user_information (3,225 of 15,102 chars); the six dropped tools are the multi-agent and background
ones marked in results/probe/tools.tsv. No arm except the cap arms touches the 65,536 output cap.

## Plan-route arms (hooks, no rewriting)

`*.hooks.json` files are hook configs for `bench/agy_run.py --route plan --hook-config "$(cat FILE)"`;
`bench/hooks/ablate_hook.py` reads them. They run on the sign-in route with no proxy.

- `plan_full.hooks.json`: hooks installed, they decide nothing (logging only; the same hook overhead as the other plan arms).
- `plan_feedback_blind.hooks.json`: read_file on any media file whose sha256 is not one of the task's input files is denied, and the browser subagent's take_screenshot is denied.
- `plan_blind.hooks.json`: every media read is denied (the target too), plus take_screenshot.
- Browser off (E1b): plan_full with no Chrome started. Effort (E7): plan_full with `--effort low`.
