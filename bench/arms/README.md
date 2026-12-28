# Arms

Each file is the ablation the proxy applies to every request of a run (parent and subagents). The
runner adds `run_id`, and for `feedback_blind` the `keep_sha256` of the task's target files.
`full` sends agy's requests unchanged (tests/test_rewrite.py checks the identity). The all-lean
system prompt keeps identity, guidelines, work_efficiently, communication_style and
user_information (3,225 of 15,102 chars); the six dropped tools are the multi-agent and background
ones marked in results/probe/tools.tsv. No arm except the cap arms touches the 65,536 output cap.
