# Experiment plan

Revised 2026-12-28 (round 2) for the owner's rule: use the agy plan quota wherever possible.

Two routes, and **both arms of every comparison run on the same route**:

- **Plan route** (sign-in, plan quota, no API charge): every arm that needs no request rewriting.
  Per-run HOME holding only agy's three sign-in files (`bench/agy_run.py --route plan`), no proxy,
  no `modelProvider`. Ablations here are done with agy's own hooks (`bench/hooks/ablate_hook.py`,
  installed as the run HOME's global hooks.json; the workspace holds no hook files). Usage comes
  from agy's own stream (per-step and result usage); no request bodies exist on this route.
- **API route** (API key through `bench/proxy/rewrite_proxy.py`): only comparisons that must
  rewrite requests (system sections, tool schemas, the recovery turn), each with its own API full
  arm. The proxy applies the rewrite to every request agy and its subagents send and logs usage.

Common: agy 1.6.4 headless (`-p`, `--dangerously-skip-permissions`, `--model gemini-4-neon-high`
unless the arm is about effort), fresh HOME per run (per problem for multi-session arms), sealed
env (SHELL=/bin/bash, empty ZDOTDIR, no key in the agent env), workspaces in ~/.cache/aha-runs,
runs serial. API cost at list price (USD per 1M: input 3.00, cached 0.15, output incl. thinking
15.00). Plan quota read with `agy usage` before and after each block.

What the plan-route hooks can and cannot do (probed 2026-12-28, results/probe/README.md "Plan
route and hooks"):

- PreToolUse `deny` on `read_file` of media works on the plan route, and hooks fire inside the
  browser subagent too (its `mcp_chrome_devtools_*` calls pass the same hook), so screenshots can be
  denied there. The agent is told the call was blocked (the reason string) and compensates.
- PreToolUse `deny` on tools by name works (invoke_subagent denied; the agent did the work itself).
  The tool stays in the schema, so this is "calls refused", not "tool absent".
- PostToolUse `overwriteResult` replaces only the text of a result: the image part of a read_file
  result is still sent (body dump). No hook can strip media; silent stripping stays API-only.
- `permissions.deny` `read_file(*.png)` in settings did not block an image read; not used.
- GEMINI.md (`<user_rules>`) and SessionStart/PreInvocation `injectSteps` can add instructions on
  the plan route but cannot remove system sections or tool schemas; lean arms stay API.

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
| E1 | H1: does Gemini under agy depend on seeing its own work through media in tool results? | "The view of its own work: Gemini measures instead" (one harness part; row in the parts figure) | body | T1 | **plan route**, F1 14 tasks x 3 arms via hooks: full (`{}` hooks, logging only); feedback-blind (`media_reads: deny_non_target` plus `deny_tools: [mcp_chrome_devtools_take_screenshot]`: reading any media file whose bytes are not one of the task's input files is refused, in the parent and the browser subagent, so the agent cannot look at its own renders or screenshots; DOM snapshot and scripts stay, which is the screenshot-replaced-by-DOM case); blind (`media_reads: deny_all` plus the screenshot deny: the target can't be viewed either; upper bound) | visual score per task; agy-reported tokens, steps, wall time; refused media reads per run (hook log); compensation classes (pixel measuring, render diffing, DOM) | 3 | plan ~32 pts | open |
| E1b | does the browser matter beyond media on/off? | one sentence in the core section | repo | T1 | **plan route**, the 4 pages with browser off (no Chrome started) vs E1's plan full | same | 3 | plan ~3 pts | open |
| E1c | does image resolution matter? | repo note | repo | T1 | API route, 6 of the 14 tasks: `lowres` vs API full | same as E1 | 2 | 24 | parked (needs main's OK) |
| E2 | H2, H3: are the IDE prompt sections, verbose tool schemas and multi-agent tools ballast? | "The parts that look heavy" | body | T2 | **API route**, F2 (4 problems x first 3 checkpoints) and the 10 F1 charts, arms: API full (`full`, own baseline, not shared with E1); all-lean (`all_lean`: 7 sections dropped, descriptions shortened, the 6 multi-agent tools removed). Stage 2 only if all-lean is not equivalent and the owner approves the extra spend | test pass fraction (F2), visual score (F1 charts); input tokens per call (sent_upstream logs); tool-use counts | 3 | 118 | open |
| E3 | H4: what does agy's recovery turn buy when the output budget is tight? | "The loop decides what a failure costs" | body | T3 | **API route**, F2 arms: `cap8k` (agy's recovery turn) vs `cap8k_plain` (recovery turn dropped: plain resend); the unit is the cut-off event. Repo check: `inject_cut` vs `inject_cut_plain` (one injected cut at call 3). Natural cut-offs and safety blocks at the default cap are counted in E2's API full runs and E1's plan runs (agy stream) | per event: next attempt succeeds, retries used, run survives; per checkpoint: pass fraction | 3 | 60 | open |
| E4 | fault-injection map of agy's loop | repo only (closed in D1: default-cap counts serve one sentence in the loop section) | repo | T3 | the 5 probe runs (probe_hello) plus one F2 checkpoint with an injected cut, to show it on a real task | what agy does (backoff and resend, recovery turn, fatal), retries, whether the run survives | 1 | 2 | open (probe runs done) |
| E5 | session state: does agy's HOME carry anything between checkpoints? | one sentence in "Rules in the prompt, rules in the loop" | repo | T4 | no new runs: diff system text and contents of consecutive E2 API-full F2 requests (timestamps masked) for anything from brain/ or implicit/; count checkpoints where the agent writes GEMINI.md or another rules file unprompted (E2 API full and E7 plan full) | presence of carried content; rules files written and injected | 0 | 0 | open |
| E6 | rules layer vs hooks layer | "Rules in the prompt, rules in the loop" | body | T5 | reuse the earlier guardrails study (no new runs; copied with provenance to docs/guardrails_summary.md and results/guardrails/): rules held 0/24 for Gemini, 6/12 and 1/12 for Claude; hooks denied every live risky call for both | as reported there | 0 | 0 | closed: owner decision 2026-12-29 |
| C1 | route check: plan full vs API full | method note | repo | T6 | no extra runs: the 10 charts (E1 plan full vs E2 API full) and the 12 F2 checkpoints (E7 plan full vs E2 API full), 3 repeats each | score difference with bootstrap CI; agy-reported tokens per run on both routes | 0 | 0 | open |
| E7 | effort: what does thinking level buy on long sessions? | one paragraph in "The parts that look heavy" | body | T6 | **plan route**, F2 arms: plan full (high) vs `--effort low`; xhigh only if low is equivalent and quota allows | pass fraction, thinking tokens (agy-reported) | 3 | plan ~11 pts | open |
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

Probes before Gate A: USD 5.9 of API (results/probe) plus USD 0.8 for the hook probes; plan quota:
5 small plan runs, weekly bucket unchanged at 85% (5-hour bucket 100% to 99%).

**API route** (proxy comparisons only; chart run USD 1.0, SCB checkpoint USD 0.8): E2 118 (F2
full 29, F2 lean 29, charts full 30, charts lean 30), E3 60, E4 2. Total about USD 180; with 30%
margin **proposed cap USD 240** (was 400). E1c parked (USD 24, needs main's OK).

**Plan route** (quota): the previous repo's runs give about 0.23 weekly points per USD of
list-price compute (54 small runs worth USD 27.7 took 6.3 points; 18 hard runs took 5.0). Per run:
chart about 0.23 points (blind about 0.3), SCB checkpoint about 0.18. E1 126 runs about 32 points,
E1b 12 runs about 3, E7 72 checkpoints about 11. Total about 46 points, about 60 with 30% margin.

Schedule against the bucket (85% now, resets 2027-01-02T01:59Z, floor 20%): before the reset run
E1 repeat 1 and E1b (about 14 points, to about 71%) plus E7 repeat 1 (about 4, to about 67%), then
re-estimate the per-run cost from `agy usage`. Remaining plan blocks (about 28 points) run before
the reset only if the bucket stays above 35% after them, otherwise after the reset. Expected low
point about 39% (all in this week) or about 67% (split). Plan blocks stop at 25% whatever the plan
says; an arm moves to the API route only with main's OK. The owner's own agy use shares this
bucket.

Checkpoint after repeat 1 of every experiment (about USD 60 API, about 18 points): re-estimate
both; if the API projection passes the cap, drop the third repeat of E2's chart arms first.

What the route split costs the post:

- E1, E1b and E7 have no request bodies: what the model saw is shown by the hook log (which reads
  were refused) and agy's stream, not by captured requests; input tokens are agy-reported per step.
- Feedback-blind is now "viewing refused with a reason" (the agent knows), not "image silently
  replaced inside a successful result". That is the realistic case (a harness without visual
  feedback), but the post must not describe it as silent stripping.
- Effects are compared within a route only. E1's effect (plan) and E2's effect (API) each have their
  own full arm; the post compares their sizes as differences, not their raw scores.
- C1 (plan full vs API full) can show whether outcomes and agy-reported tokens agree across routes;
  it cannot show that the requests are the same (the plan backend's request is not visible) or why
  they differ.


## Round 3 additions (owner, 2026-12-29): why (body, re-analysis of existing logs only)

| id | question | evidence from existing runs | serves | close when |
|---|---|---|---|---|
| A1 | Why does Gemini measure pixels in code instead of trusting the image? | per run timeline of feedback events (image read, pixel probe, render diff) and the next plot.py edit; what each probe measures (colour, position, size, text); does the next edit change the measured quantity | why section, para 1-2 | timeline table and one transcript excerpt; or two analyses change no sentence |
| A2 | Why do the stripped prompt, schemas and multi-agent tools not matter? | full-arm use of what lean lacks (subagent, swarm, browser, IDE tools); tool-call mix full vs lean; prompt instructions that show in behaviour | why section, para 3 | tool-use table |
| A4 | What the model does on a truncated turn under the 8K cap | E3 proxy logs: thinking vs text tokens on cut calls, what the next attempt does after a recovery turn vs plain resend | loop section | per-event table by repeat 3 |

Cost: CPU only, no new agy runs. Unmeasurable parts are labelled hypotheses in the text.

Reframe (owner, 2026-12-29): A1-A4 each become the "why" of one harness part in the post
(A2 prompt and tools, A4 loop policy, A1 feedback channel; A3 a one-line page limitation). E1d page
rerun not approved: E1-12 closes as a stated limitation.

## Status at the end of the runs (2026-12-29)

| id | status |
|---|---|
| E1 | done, 10 charts x 3 repeats (pages x 1); serves "the view of its own work" |
| E1b | done, 1 repeat; repo only (pages say nothing about seeing, E1-12) |
| E1c | not run (scope); parked |
| E2 | done: coding 2 repeats, charts 1; repeat 3 stopped incomplete and excluded (owner) |
| E3 | done, 2 repeats (repeat 3 not run, owner stop) |
| E4 | done, 1 run; repo only |
| E5 | closed: served the dropped rules section (owner decision 2026-12-29) |
| E6 | closed: owner decision 2026-12-29 |
| C1 | done; method note |
| C3 | done (tests/test_rewrite.py); method note |
| E7 | done, 2 repeats; xhigh parked |
| A1, A2, A4 | done (analysis/why.py) |

# Round 2 design (Phase 1 again, owner 2026-12-29: Gate B not accepted)

Why: the first design spent about 60% of runs on charts, tested the loop only under an 8K cap
(0 natural cut-offs in 1,311 default-cap calls), and had 4 coding problems x 2 repeats. The topic
is which parts of agy's harness carry Gemini, so the new runs are long coding sessions only.

## Zero-cost evidence gathered first (journal round 8)

- Real failure rates on agy's API route, 2,559 calls: 0 HTTP 429/503, 0 real 500, 0 empty or
  malformed responses, 0 SAFETY, 0 MAX_TOKENS at the default cap. One upstream disconnect became a
  500 in our proxy and agy ended the session (1 in 132 sessions; proxy fix: return 503).
- Terminal-Bench (the comparison post's 6 tasks, agy on the plan route, gemini-harness-bench
  results/anatomy/runs.tsv and loop_events.tsv): agy had 0 safety blocks and 0 cut-offs; its only
  events were 11 empty responses retried by agy, all on interleaved-vigenere (3 of 18 runs). Single
  responses of 72K to 83K output tokens on session-window-debug would be cut at the API route's
  65,536 cap (about one per run, estimate). (Corrected in review P2: the 3 safety-blocked runs were
  Claude Code's.)
- Context management (results/probe/x4): agy cuts run_command output above about 10 KB from the
  middle (pointer to the full file), and compacts history into a summary above 512K tokens
  (`AGY_CLI_AUTO_COMPACT_OVERRIDE`; one probe confirmed the summary replaces tool outputs). In our
  runs: 0 compactions (largest prompt 156K), 61 truncations, all in E1 blind runs.
- Variance: SCB first-3-checkpoint scores sit near the ceiling (full arm 0.66 to 0.99,
  within-problem repeat sd 0.04); more checkpoints per session are needed, not only more problems.

## Tasks

- **F2 (SlopCodeBench, 10 problems, checkpoints 1 to 4, one session per checkpoint):** l2m, xjq,
  mvvault, database_migration, cfgpipe, forge, migrate_configs, env_manager, etl_pipeline, recli (H).
  About USD 1.15 per checkpoint on the API route at high (E2), so about 4.6 per run.
- **F3 (Terminal-Bench 4.1.0, the comparison post's 6 tasks, same pins):** API route at the default
  cap, harbor on local Docker with host networking for builds and trials (as in the comparison
  post; no daemon change). About USD 2.3 per run (list price from that post), about 12 min.
- Charts and pages: no new runs. E1 stays as one short row; E2, E3 and E7 become pilots in the repo.

## Experiments (arms named by the part they remove)

| id | part | arms | tasks x repeats | decision rule (pre-registered) | expected precision | API USD | plan pts |
|---|---|---|---|---|---|---:|---:|
| X1 | prompt ballast: IDE prompt sections, tool text, multi-agent tools | full, lean (E2 rewrite) | F2 10 x 1; F3 6 x 2 | F2 equivalent if the 95% CI of the paired mean difference lies in +/-0.05; worse if CI below 0 and diff <= -0.05; else inconclusive. F3 descriptive (cost, events) | F2 half-width about 0.04 (sd of paired diff about 0.06, estimate) | 143 | 0 |
| X2 | loop: recovery turn after a failed response, in real use | full (X1 full + 1 rep), recovery stripped (plain resend, C3-tested rewrite) | F3 6 x 3 | per natural event: next attempt usable, run survives; a claim about real use only if each arm has >= 10 natural events and the per-event CI excludes 0; otherwise report event rates per 100 calls and keep the claim to tight budgets | depends on event count (estimate 5 to 20 per arm) | 55 | 0 |
| X3 | loop vs output budget | recovery vs plain at 16K and 32K caps (8K = E3, default = X1) | F2 original 4 x cp1-3 x 2 | curve of cut-off rate and pass-fraction gap by cap; the plain arm runs at a cap only if the recovery arm's cut rate there is >= 5% of calls | per-cap pass gap half-width about 0.25 (E3-like) | 56 to 112 | 0 |
| X4 | context management (output cut at 10 KB, compaction at 512K) | measure in every X1, X2, X5 session; ablate (proxy restores full output, or compaction off) only if a mechanism fires in >= 10% of sessions | from X1, X2, X5 | as X1 | | 0 (round 2 within cap if it fires) | 0 |
| X5 | thinking level (agy's default high vs low) | plan route high, low | F2 10 x 2 | as X1 | half-width about 0.05 | 0 | about 16 |
| C1 | route check | X5 high vs X1 full | F2 10 | method note | | 0 | 0 |
| C3 | rewrite fidelity | unit tests for every rewrite (lean, plain resend, caps, any X4 rewrite) | | must pass before counted runs | | 0 | 0 |

Repeats: F2 within-problem sd is 0.04 at full, so problems buy more precision than repeats; one
repeat per problem for X1 and two for X5 (low was noisier, sd 0.12). F3 is binary per run with
repeat noise explaining about half the variance, so it carries events and cost, not score tests.

Budget: X1 143 + X2 55 + X3 56 to 112 = 254 to 310, plus about 15% contingency, about USD 300 new.
Spent USD 140.59, so the cap rises from 240 to 450 (stop at about 440). Priority if spend runs
ahead: X1, then X2, then X3 (16K only). Plan bucket: about 16 points (55% now, resets 2027-01-02;
hard stop 25%). Wall time: about 35 h on the API lane (serial), about 12 h on the plan lane.

## What each result changes in the post

- X1 equivalent: "the IDE manual and multi-agent tools are ballast for Gemini, within +/-0.05";
  not equivalent: which of prompt or tools (split in round 2) becomes the story.
- X2 enough events and a clear per-event gain: "the loop's recovery carries real sessions";
  otherwise: "it rarely fires (rate per 100 calls on real tasks) and matters once the budget is tight".
- X3: the cap where cut-offs and the recovery gap appear (practical guidance for builders).
- X4: how often agy's context management acts in long sessions; ablated only if it acts.
- X5 equivalent: thinking low is a 4x cheaper setting with no detectable loss on these tasks.

## Existing sections

E1 one row; E2, E3, E7 replaced by X1, X3, X5 (pilots in the repo); pages one line. Title until the
results: "Taking Apart Google's Agent Harness, One Part at a Time"; stronger only if X1 and X2 hold.


## Round 2 design after plan review P2 (2026-12-29)

P2 (docs/reviews/P2) confirmed 7 gaps; the design changes:

- **X2 becomes staged.** X1's Terminal-Bench full arm runs 6 x 3 at the default cap first, and its
  natural events are counted per run, task and type (cut-off, empty response, safety, error). The
  recovery-stripped arm runs only if events occur in >= 4 runs on >= 2 tasks (or the
  session-window-debug cut reproduces), and then only on the tasks that fire, judged at run level
  with a bootstrap clustered by run. Otherwise there is no stripped arm and the post reports event
  rates per 100 calls on real tasks, with the loop claim kept to tight budgets (E3).
- **X3 16K and 32K cut.** On existing default-cap calls only 3.4% exceed 16K and 1.3% exceed 32K,
  below the 5% gate. Replaced by a zero-cost counterfactual curve: share of calls each cap would
  cut, from the E2 and X1 timelines (5.3% at 12K). A 12K run in both arms (F2 10 x 1, about USD 70)
  is offered at Gate A as optional, with a false branch (gap CI inside +/-0.1 means "no help at 12K").
- **X5 rule is non-inferiority.** Low is non-inferior if the lower bound of the 95% CI of
  (low minus high) is above -0.05; better if the CI lies above 0 and the difference is >= 0.05;
  else inconclusive. Expected half-width about 0.066 at 10 problems (P2). Arms: high 10 x 1
  (doubles as the C1 route check), low 10 x 2; per-checkpoint passes recorded.
- **X1 Terminal-Bench lean 6 x 1** (descriptive only).

| id | runs | API USD | plan pts |
|---|---|---:|---:|
| X1 | F2 10 x 1 per arm (88); F3 full 6 x 3 (41), lean 6 x 1 (14) | 143 | 0 |
| X2 | stripped arm on firing tasks only, if the gate passes | 0 to 41 | 0 |
| X3 | counterfactual curve; optional 12K run | 0 (optional 70) | 0 |
| X4 | measured in every session | 0 | 0 |
| X5 | high 10 x 1, low 10 x 2 (plan route) | 0 | about 12 |

Core spend about USD 143 to 184, plus 15% contingency, about 165 to 212 new. With USD 140.59 spent,
the cap rises from 240 to 360 (stop at about 350); with the optional 12K run, to 440.
