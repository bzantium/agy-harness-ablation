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
| E1 | H1: does Gemini under agy depend on seeing its own work through media in tool results? | "Gemini's eyes are in the tool results" (core, main figure) | body | T1 | F1, 14 tasks x 3 arms (bench/arms): full; feedback-blind (`keep_target`: media whose bytes match the task's target kept, every other image stripped in parent and subagent requests, so the agent cannot see its own renders or screenshots; on pages the DOM snapshot stays, which is the screenshot-replaced-by-DOM case); blind (all media stripped; upper bound, also hides the spec) | visual score per task; calls, tokens, wall time; when and how often the agent views its own render (full arm); compensation classes (pixel measuring, render diffing, DOM) | 3 | 140 | open |
| E1b | does resolution or the browser matter beyond media on/off? | one sentence in the core section | repo | T1 | 6 of the 14 tasks: low-res (`lowres`); the 4 pages with browser off (no Chrome) | same | 2 | 22 | parked until the repeat-1 checkpoint (P1-8) |
| E2 | H2, H3: are the IDE prompt sections, verbose tool schemas and multi-agent tools ballast? | "The parts that look heavy" | body | T2 | F2 (4 problems x first 3 checkpoints) and the 10 F1 charts, arms: full (shared with E1/E3); all-lean (`all_lean`: 7 sections dropped, descriptions shortened, the 6 multi-agent tools removed, no output cap). Stage 2 only if all-lean is not equivalent: one arm per component (`lean_system`, `short_tools`, `no_multiagent`; needs approval if over the cap) | test pass fraction (F2), visual score (F1 charts); input tokens per call (from sent_upstream logs); tool-use counts (any subagent or swarm call in full) | 3 | 90 | open |
| E3 | H4: what does agy's recovery turn buy when the output budget is tight? | "The loop decides what a failure costs" | body | T3 | F2 arms: `cap8k` (agy's recovery turn) vs `cap8k_plain` (the recovery turn dropped: a plain resend); the unit is the cut-off event. Repo check: `inject_cut` vs `inject_cut_plain` (one injected cut at call 3, so both arms get the same event) | per event: next attempt succeeds, retries used, run survives; per checkpoint: pass fraction; at the default cap (all full-arm runs): natural cut-offs, safety blocks, retryable errors per run | 3 | 60 | open |
| E4 | fault-injection map of agy's loop | same section, one figure | body | T3 | the 5 probe runs (probe_hello) plus one F2 checkpoint with an injected cut, to show it on a real task | what agy does (backoff and resend, recovery turn, fatal), retries, whether the run survives | 1 | 2 | open (probe runs done) |
| E5 | session state: does agy's HOME carry anything between checkpoints? | one sentence in "Rules in the prompt, rules in the loop" | repo | T4 | no new runs (P1-7): diff the system text and contents of consecutive full-arm F2 requests (timestamps masked) for anything from brain/ or implicit/; count checkpoints where the agent writes GEMINI.md or another rules file unprompted. Only if rules files appear: a `<user_rules>`-stripped arm, 2 repeats (about USD 20, needs approval) | presence of carried content; rules files written and injected | 0 | 0 | open |
| E6 | rules layer vs hooks layer | "Rules in the prompt, rules in the loop" | body | T5 | reuse antigravity-guardrails results (no new runs): rules held 0/24 for Gemini, 6/12 and 1/12 for Claude; hooks denied every live risky call for both | as reported there | 0 | 0 | open |
| C1 | route check: plan route vs API route, full arm | method note | repo | T6 | only if the owner moves the full arm to the plan (P1-9): 6 F1 charts + 2 F2 checkpoints on both routes | agy-reported tokens vs proxy tokens; score | 2 | plan quota only (about 2%) | open (conditional) |
| C2 | effort xhigh vs high on the full arm | parked unless E2 shows thinking-limited failures | repo | T6 | F2 | pass fraction, thinking tokens | 1 | 15 | parked |
| C3 | rewrite fidelity | method note | repo | T2 | proxy unit test: each rewrite changes only its target; zero-ablation arm sends byte-identical bodies | pass/fail | 0 | 0 | open |

## Decision rules (fixed before E1, revised after plan review P1)

- Paired difference per task (F1) or per problem (F2: the mean over its checkpoints, since
  checkpoints share a workspace): median over repeats of (arm score minus full score). 95% CI by
  bootstrap over tasks or problems. Noise: the median within-arm repeat range of the full arm.
- After repeat 1, report the CI half-width each comparison can reach (the detectable difference);
  if it exceeds 10 points on F2, add SCB problems (within the cap) before any "no effect" claim.
- H1: feedback-blind "hurts" if its paired difference to full is at most -0.05 on the visual score
  (0 to 1) with a CI excluding 0; "equivalent" if the CI lies inside +/-0.05; otherwise
  inconclusive. Blind is reported against the same rule as the upper bound.
- H2/H3: all-lean is "equivalent" if the CI lies inside +/-5 points of test pass rate (F2) and
  +/-0.05 visual score (F1 charts); "worse" if the difference is -10 points or more with a CI
  excluding 0; otherwise inconclusive (the post then says "no detectable effect at this size").
- H4: per cut-off event, P(next attempt returns a usable response) and P(run survives) under the
  recovery turn vs plain resend; "holds" if the recovery-turn arm is higher with a CI (bootstrap over
  events, clustered by run) excluding 0; "false" if the CI lies inside +/-10 points; checkpoint pass
  fraction reported alongside.
- Ceiling or floor: a task that every arm solves fully (or none) in every repeat is reported but not
  counted in paired differences.

## Compute

Probes before Gate A: USD 4.9 of API (results/probe), no plan quota.

Estimate from the probes (chart run USD 0.99, the blind arm about 1.3x longer as in probe_image; SCB
checkpoint USD 0.64 to 0.95, taken as 0.8; a page run assumed like a chart): E1 140, E2 90 (F2 full
30, F2 lean 30, chart lean 30), E3 60, E4 2, E5 0, C1 plan quota only if chosen; E1b 22 parked.
Total about USD 290, plus 30% for follow-ups (more SCB problems if the detectable difference is too
wide, stage 2 of E2): **proposed cap USD 400**, with a checkpoint after repeat 1 of E1 to E3 (about
USD 100): re-estimate, and if the projection passes the cap, drop the third repeat of E2's chart arm
first, then E1's blind arm to two repeats. Option for the owner: run the full arm on the plan quota
(the natural route), about USD 70 moved to roughly 11% of the weekly Gemini bucket; it puts a route
difference between the full arm and every ablated arm (then C1 measures it), and E3 still needs
API runs.
