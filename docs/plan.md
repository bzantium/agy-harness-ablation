# Experiment plan

All arms run agy 1.6.4 headless (`-p`, `--dangerously-skip-permissions`, `--model gemini-4-neon-high`)
on the API-key route through `bench/proxy/rewrite_proxy.py`, which applies the arm's rewrite to
every request agy (and any subagent it starts) sends, and logs usage per call. Fresh HOME per run
(per problem for multi-session arms), sealed env (SHELL=/bin/bash, empty ZDOTDIR, placeholder key
only), workspaces in ~/.cache/aha-runs. Runs are serial (the proxy reads one active ablation).
Cost is recomputed from the proxy log at list price (USD per 1M: input 3.00, cached 0.15,
output incl. thinking 15.00).

## Task families

| family | tasks | grading | why it fits agy | probe cost |
|---|---|---|---|---|
| F1 Eyes (visual build) | 10 ChartMimic direct-mimic charts (Apache-2.0; one per chart type, fixed seed) + 4 Design2Code pages (screenshot to HTML; ODC-BY) | ChartMimic's code-trace metrics (text, layout, type, color F1) for charts; Design2Code's visual metrics (block match, text, position, color, CLIP) for pages; both automatic, no LLM judge | agy returns images, PDFs and video as media inside tool results, and its browser subagent screenshots pages; the agent can look at its own render | USD 0.99, 28 calls, 6 min for one bar chart |
| F2 Long horizon (multi-session) | 4 SlopCodeBench problems (Easy/Medium), first 3 to 4 checkpoints each, one agy session per checkpoint in the same workspace | the problem's own hidden pytest suite per checkpoint (pass fraction) | long sessions with large thinking per call (up to 20K tokens per call in the probe), so the output budget and recovery turn bite; multi-session state (`brain/`, `implicit/`, rules files) | USD 0.64 to 0.95 and 4 to 6 min per checkpoint (file_backup cp1-2; 21/32 and 10/18 tests) |

Wide or parallel tasks (subagent-heavy) are not a family: HarnessTax and the parallel-subagents
paper already measure subagent cost and gain; here the multi-agent tools are an arm on F1 and F2,
where the question is whether agy uses them unprompted.

## Experiments

| id | question (hypothesis) | serves | where | thread | setup | metric | repeats | est. USD | status |
|---|---|---|---|---|---|---|---:|---:|---|
| E1 | H1: does Gemini under agy depend on seeing media in tool results? | "Gemini's eyes are in the tool results" (core, main figure) | body | T1 | F1, 14 tasks x 3 arms: full; blind (all media stripped from tool results, note left in text); feedback-blind (the target image kept, every later image stripped: the agent cannot see its own renders) | visual score per task; calls, tokens, wall time; how the agent compensated (pixel measuring, render diffing, looking) | 3 | 115 | open |
| E1b | does resolution or the browser matter beyond media on/off? | one sentence in the core section | repo | T1 | 6 of the 14 tasks: low-res (mediaResolution forced LOW); the 4 pages with browser off (no Chrome) | same | 2 | 22 | open |
| E2 | H2, H3: are the IDE prompt sections, verbose tool schemas and multi-agent tools ballast? | "The parts that look heavy" | body | T2 | F2 (4 problems x first 3 checkpoints) and the 10 F1 charts, arms: full (shared with E1/E3); all-lean (7 sections dropped, descriptions shortened, 6 multi-agent tools removed). Stage 2 only if all-lean differs beyond noise: one arm per component (needs approval if over the cap) | test pass fraction (F2), visual score (F1 charts); input tokens per call; tool-use counts (subagent calls in full) | 3 | 90 | open |
| E3 | H4: what does agy's recovery turn buy under a tighter output budget? | "The loop decides what a failure costs" | body | T3 | F2 arms: cap 65,536 (agy default, = E2 full) vs 16,000 with agy's recovery turn vs 16,000 with the recovery turn replaced by a plain resend (proxy drops the injected user turn) | pass fraction; cut-off events per run; runs ended by exhausted retries | 3 | 60 | open |
| E4 | fault-injection map of agy's loop | same section, one figure | body | T3 | probe_hello and one F2 checkpoint: inject 429, 503, 500, MAX_TOKENS with no text, SAFETY at call k | what agy does (backoff and resend, recovery turn, fatal), retries, whether the run survives | 2 | 3 | open (probe done once) |
| E5 | H5: does agy's HOME state matter between sessions? | one paragraph in "Rules in the prompt, rules in the loop" | repo | T4 | F2: carry HOME vs fresh HOME per checkpoint; plus `<user_rules>` stripped | pass fraction; whether rules files were written and injected | 2 | 20 | open |
| E6 | rules layer vs hooks layer | "Rules in the prompt, rules in the loop" | body | T5 | reuse antigravity-guardrails results (no new runs): rules held 0/24 for Gemini, 6/12 and 1/12 for Claude; hooks denied every live risky call for both | as reported there | 0 | 0 | open |
| C1 | route check: plan route vs API route, full arm | method note | repo | T6 | 6 F1 charts + 2 F2 checkpoints on the plan (natural route, cannot be rewritten) vs API full arm; token counts and scores | agy-reported tokens vs proxy tokens; score | 2 | plan quota only (about 2%) | open |
| C2 | effort xhigh vs high on the full arm | parked unless E2 shows thinking-limited failures | repo | T6 | F2 | pass fraction, thinking tokens | 1 | 15 | parked |
| C3 | rewrite fidelity | method note | repo | T2 | proxy unit test: each rewrite changes only its target; zero-ablation arm sends byte-identical bodies | pass/fail | 0 | 0 | open |

## Decision rules (fixed before E1)

- Per task, arm effect = median over repeats of (arm score minus full score). An arm "changes the
  result" when the pooled paired difference over tasks has a 95% bootstrap CI (tasks resampled)
  that excludes 0 and its magnitude exceeds the largest within-arm repeat range median (noise).
- H1 holds if blind is below full by at least 0.10 on the visual score (0-1) with a CI excluding 0;
  false if the CI includes 0 and |difference| < 0.05.
- H2/H3 hold if all-lean is within 5 points of full on test pass fraction (CI includes 0); false if
  it is 10 or more points lower with a CI excluding 0.
- H4 holds if plain resend at 16K is lower than recovery-turn at 16K by at least 5 points with a CI
  excluding 0, or ends more runs early.
- Ceiling or floor: a task that every arm solves fully (or none) in every repeat is reported but not
  counted in paired differences.

## Compute

Probes before Gate A: USD 4.9 of API (results/probe), no plan quota.

Estimate from the probes (chart run USD 0.99; SCB checkpoint USD 0.64 to 0.95, taken as 0.8; a
page run assumed like a chart): E1 115, E1b 22, E2 90 (F2 full 30, F2 lean 30, chart lean 30), E3 60, E4 3,
E5 20, C1 plan quota only (about 2% of the weekly bucket). Total about USD 310, plus 30% for
follow-ups: **proposed cap USD 400**, with a checkpoint after repeat 1 of E1 to E3 (about USD 100):
re-estimate, and if the projection passes the cap, drop E1b first, then E5, then the third repeat
of E2's chart arm. Option for the owner: run the full arm on the plan quota (the natural route),
about USD 70 of the estimate moved to roughly 11% of the weekly Gemini bucket; it puts a route
difference between the full arm and every ablated arm (C1 measures it), and E3 would still need an
API full arm.
