# Journal

## Round 0: Phase 0 intake and Phase 1 brief and plan, step plan-review, 2026-12-28

- **Ran:** probes only (results/probe/README.md): request capture and anatomy on the API-key route;
  multimodal paths (image, PDF, video, browser subagent with and without Chrome); media stripped;
  fault injection (429, 503, 500, MAX_TOKENS, SAFETY); lean rewrite; `--effort` mapping; subagents
  and swarm on the API key; memory across two sessions; cost probes for SlopCodeBench (file_backup
  cp1-2) and one ChartMimic chart.
- **Compute:** Gemini API USD 4.9 over 24 runs (158 calls), under the USD 10 probe limit; agy plan
  quota untouched (weekly Gemini 85% remaining, resets 2027-01-02).
- **Versions:** agy 1.6.4 (fixed by the owner's brief); LiteLLM not used: a new aiohttp proxy
  (`bench/proxy/rewrite_proxy.py`) forwards agy's native Gemini requests, rewrites them per arm and
  logs usage; scb-problems at 9cd9ca3; ChartMimic preview shard 0 (HF, 2025-06-17).
- **Decisions:** Gate 0 skipped (owner gave the topic). Repo created from research-repo's template
  as `agy-harness-ablation` (pipeline test passes; 9 tests with the rewrite tests). All ablation
  arms on the API-key route through the rewriting proxy (the plan route cannot be rewritten or
  captured); plan route only as reference check C1. Families: F1 Eyes (ChartMimic + Design2Code,
  owner's multimodal addition, 2026-12-28) and F2 SlopCodeBench (multi-session); a wide/parallel
  family dropped (HarnessTax and the parallel-subagents paper already cover subagent cost; agy's
  multi-agent tools become an arm instead). Terminal-Bench excluded (owner). The guardrails study is
  folded in as one section from existing results (owner, 2026-12-28; E6, no runs; the guardrails
  repo stays private and unlinked). Runs are serial because the proxy reads one active ablation.
  One headless Chrome per run, started by the runner with its own HOME (the browser subagent needs
  `$HOME/.config/google-chrome/DevToolsActivePort`); autoblog's Chrome left alone.
- **Next:** plan review round 1 (P1), then Gate A.

## Round 1: Phase 1 plan review P1, step plan-review, 2026-12-28

- **Ran:** plan review P1 (docs/reviews/P1/: lenses method, promise, scope as subagents with the
  review.js prompts, merged by hand, two skeptic subagents); one smoke run of the fixed
  feedback-blind arm on the chart probe.
- **Compute:** Gemini API about USD 6 in all of Phase 0 and 1 (results/probe/probe_runs.tsv);
  plan quota untouched.
- **Review:** 12 gaps (5 high, 3 medium, 4 low); 9 sent to skeptics, 8 confirmed, 1 refuted (the
  rules-vs-hooks section stays: the owner asked for it, with the Gemini/Claude contrast).
- **Decisions:** P1-1 feedback-blind now keeps media by sha256 of the task's input files (agy sends
  image bytes unchanged, checked on probe_image and probe_chart), in parent and subagent requests;
  P1-2 arms frozen in bench/arms; P1-3 equivalence rules with problems as the resampling unit and a
  detectable-difference check after repeat 1; P1-4 E3 moved to an 8K cap with the cut-off event as
  the unit; P1-5 promise reworded (the loop decides what a failure costs once the budget is tight;
  hooks enforce what prompt rules cannot), natural loop events counted in every full-arm run; P1-6
  feedback-blind is the headline contrast, blind the upper bound; P1-7 E5 replaced by free request
  diffs; E1b parked; C1 conditional on the plan option; E4 without repeats. Cap proposal kept at
  USD 400 (estimate USD 290 plus 30%).
- **Next:** Gate A (owner). After approval: GitHub repo (private), ChartMimic and Design2Code task
  builders and graders, SCB problem choice (4 Easy/Medium, chosen before any counted run), then
  repeat 1 of E1 to E3 and the cost checkpoint.

## Round 2: plan-quota redesign (2026-12-28)

- **Asked:** the owner wants the agy plan quota used wherever possible; same-route rule for every
  comparison; probes at most USD 5 API and 3% plan.
- **Owner decisions (same day):** repo name approved (GitHub private), guardrails table copied with
  provenance, one headless Chrome per page run in series, F1 and F2 approved, parallel family out.
  Recorded in docs/brief.md.
- **Probes:** 7 hook runs (results/probe/README.md "Plan route and hooks"), USD 0.84 API, weekly
  bucket unchanged at 85%. PreToolUse deny works on the plan route, in the browser subagent too;
  PostToolUse overwriteResult leaves the image part in the request; permissions.deny with a glob did
  not block a read.
- **Changes:** `bench/agy_run.py --route plan --hook-config`, `bench/hooks/ablate_hook.py`, frozen
  hook arms (bench/arms/*.hooks.json). E1 and E1b moved to the plan route, E7 (effort) added on the
  plan route, E2 gets its own API full arm, C1 needs no extra runs, lowres parked as E1c. API cap
  proposal USD 240 (estimate 180 plus 30%); plan about 46 points (60 with margin), scheduled around
  the 2027-01-02 reset. docs/guardrails_summary.md and results/guardrails/ copied from the earlier
  study.
- **Next:** main relays the owner's OK on the cap; then task builders, graders, SCB problem choice,
  repeat 1 and the checkpoint.

## Round 3: Phase 2 round 1, repeat 1 and the cost checkpoint (2026-12-28)

- **Phase 2, step 1 (exp-review-1 pending).** Built F1 (10 ChartMimic charts, one per type, and 4
  Design2Code pages, seed 20261228; bench/f1/) and the F2 driver (l2m, xjq, mvvault,
  database_migration, seed 20261228, checkpoints 1 to 3). Graders: ChartMimic's own evaluators at a
  pinned commit plus a render SSIM (ours, the only chart metric that sees data positions); pages by
  screenshot SSIM and visible-word F1 (no LLM judge, no CLIP: deviation from the plan, which named
  Design2Code's metrics; theirs need a heavier pipeline). Fixed before counted runs: the chart grader
  scored a figure closed after saving as empty (plt.close neutralized for every arm).
- **Common hooks on every run** (both routes): no agent-started browser, no package installs; the
  venvs are read-only. Chrome only for pages, one per run.
- **Repeat 1 done** (tag agy164-2026-12-28): E1 42, E1b 4, E7 8 (plus 8 of repeat 2), E2 28, E3 8.
  Read: removing the agent's look at its own render costs little (charts -0.06 code-trace, SSIM
  unchanged, CIs include 0); the agent measures pixels with code instead (pixel probes of the
  target rise with every refusal). Pages: no arm ever rendered its page (browser subagent never
  called, shell browsers denied), so pages show the no-feedback case in every arm. No run in any
  arm called a subagent or swarm. All-lean equivalent or better (charts +0.01, F2 +0.04) with
  first-call input 12K to 4K tokens. E3: under an 8K output cap the recovery turn arm passed 0.46
  of tests vs 0.17 for a plain resend. Effort low not worse than high on F2 (+0.05). Plan vs API
  full: within 0.02.
- **Spend:** API USD 75.5 (incl. a 3.55 smoke run); plan bucket 85% to 64%.
  Projection at 3 repeats: API about USD 223; with E2's chart arms at 2 repeats about 202.
- **Next:** report the checkpoint to main; repeat 2 running (E1 floor 45%, then repeat 3 after the
  2027-01-02 reset); E4 queued.

## Round 4: Phase 2 experiment review E1 (2026-12-28)

- **Review** (docs/reviews/E1): method, repro and scope lenses, one skeptic; 11 gaps, all 6 checked
  ones confirmed (ledger E1-1 to E1-11).
- **Acted:** media reads now classified (own render, diff image, target crop, input): feedback-blind
  refuses zoomed target crops too, and on pages every derived image is a target crop. Pixel-reading
  commands happen in every arm; refusing renders adds about 2.6 per run, hiding the target adds 9.
  Verdict columns by the plan rule: SSIM equivalent, code-trace inconclusive (noise 0.25). E3 by its
  own unit: per event +0.08, CI [-0.19, 0.40] (inconclusive at repeat 1); pass fraction +0.29.
  No natural cut-off in 921 default-cap calls. SCB regrade path (archived workspaces match).
- **Scope cuts:** pages and E1b at 1 repeat, E2 chart arms at 1 repeat, E7 at 2 repeats, xhigh
  parked. API projection about USD 181 at the end; plan about 12 more points.
- **Framing:** the core claim waits for E3 repeats 2 and 3 and goes to main/owner before the draft
  (asked at the checkpoint).

## Round 5: owner decision and the "why" analyses (2026-12-29)

- Owner approved the new promise (brief). Correction sent to main: the +40% cost is the blind arm;
  feedback-blind costs +11% [+0.02, +0.21 USD] with equivalent SSIM; probes +2 vs +9.4.
- E1 repeats 2 and 3 done (plan bucket 64 to 54%). E3 at 2 repeats: per event +0.15 [-0.02, 0.33].
- analysis/why.py (A1-A4) from compact timelines (results/raw/<tag>/timelines, home paths
  replaced): target probes are 95% before the first draft (spec extraction: positions and sizes
  52%, colours 25%); full never calls the six tools lean removes (0 of 707 calls); every page run
  hit our own browser-command refusal before any render (E1-12); after a cut-off, the recovery
  turn shortens the next thought (median 5,400 vs 8,000 tokens).

## Round 6: Phase 3 draft, harness-parts rework (2026-12-29)

- First draft led with the pixel-measuring finding (owner-approved story of the morning). A claim
  checker found 18 overstatements (equivalence margin vs half-width, 503 retried not fatal, seven
  app sections, page cause stated as fact, l2m floor); all folded into the rework.
- Owner change of course (relayed by main, brief): the post goes part by part through the
  harness; vision is one part. New tables in analysis/why.py: why_parts (score and paired cost
  change per removed part, with CIs), why_a2_input_per_run / by_call, why_a4_next_call. Effort low
  costs 77% less per problem (paired, CI -87 to -68%) with no detectable loss.
- Figures: parts (main), prompt_by_call, cutoff_next in the post; feedback_mix and output_cost kept
  in docs/figures only. Cover: three machine-teardown candidates, A (bench) chosen.
- Fresh readers 1-3 on the rendered preview (docs/reviews/F1): all three remembered the promise;
  fixes each round (terms, method note, ending scoped to the tight budget and the one loop policy tested).
- Numbers still marked FINAL: E2 F2 and E3 repeat 3 not landed; rerun summary.py, why.py, plots.py,
  then recheck the loop section and the parts figure.

## Round 7: draft review D1 acted on (2026-12-29)

- Gap 0: cut-off mechanism rewritten from the corrected a4 (58% / 76% of cuts while thinking; the
  recovery turn moves the next call's budget from thinking to writing: output 59% vs 41%, finish
  36% vs 21%, tool call 44% vs 28%). cutoff_next is now two panels (thinking, output);
  why_a4_next_call gains next_call_output.
- Gaps 1-14 in the post: looks at own renders stated (3.5 a run, 22% followed by an edit); closing
  no longer says "nothing mattered"; thinking level scoped (sign-in setup, default cap, 2 repeats,
  no mechanism, per run); pages one sentence in the method note; first call "about a third";
  counters nested; guardrails linked to docs/guardrails_summary.md; retry handling the same in both
  arms; closing heading a claim; repo line to #reproduce; blind half a sentence; +11% cost reason
  labelled a hypothesis; pixel trace trimmed.
- Repo docs: results.md note on why_parts (paired cost) and the two counters; plan.md E1 serves
  repointed, E4 repo-only, A3 moved to notes.md Parked threads; brief Flow and Structure updated.
- More repeat-3 cells landed (E2 F2, natural cut-offs 1,363 calls); FINAL markers stay.

## Round 6: guardrails section dropped (owner, 2026-12-29)

- The rules-layer section left the post (doesn't fit the harness-parts topic). Its copied summary
  and tables (docs/guardrails_summary.md, results/guardrails/) are removed from the repo, since no
  sentence uses them; the original study keeps them. Older docs mention them only as history.

## Round 7: runs stopped (owner, 2026-12-29 05:20)

- No more runs: chain, E2 repeat 3 and its agy process stopped by main. E2 repeat 3 had finished
  2 of 4 problems (l2m and xjq, both arms); E3 repeat 3 never started. The four E2 r3 cells, their
  artifacts and one timeline moved to results/raw/excluded-agy164-2026-12-28/ (not counted), so
  every E2 comparison has the same repeats on every problem (2 on coding, 1 on charts). E3 stays at
  2 repeats: pass fraction +0.275 [0.009, 0.541]; per cut event +0.149 [-0.023, 0.325], inconclusive.
- API spend at the stop: USD 140.59 (proxy log), of the 240 cap.

## Round 8: Phase 1 again (owner, 2026-12-29: Gate B not accepted)

- Zero-cost evidence for the new design: agy failure rates from our proxy logs (2,559 API calls:
  no natural 429, 503, 500, empty, safety or default-cap cut-off; one disconnect turned into a
  fatal 500 by our proxy); Terminal-Bench events from gemini-harness-bench run tags (E5,
  results/anatomy/runs.tsv and loop_events.tsv: agy 11 retried empty responses on
  interleaved-vigenere, 72K to 83K responses on session-window-debug); context management from one
  plan-route probe (results/probe/x4: 10 KB output cut, 512K compaction; plan bucket 56 to 55%).
- Round 2 design in plan.md; plan review P2: 7 gaps, all confirmed; X2 staged, X3 cut to a
  counterfactual curve, X5 non-inferiority, cap request 360 (440 with an optional 12K run).

## Round 9: round 2 runs (2026-12-29)

- X5 (plan route, SCB 10 x cp1-4, high x1, low x2): low non-inferior, diff -0.002 [-0.019, 0.011].
- X1 SCB on the API lane, serial. The Terminal-Bench block (24 trials) runs 3 trials at a time on
  the owner's request, each worker with its own proxy instance (port, ablation file, call log) so
  attribution can't mix; spend guard sums every log. Wall time and latency of TB trials are
  therefore not comparable to serial runs (not a headline metric).
- X1 done: SCB equivalent (+0.001 [-0.004, 0.006]); TB full 11/18 at the default cap with 8
  natural events in 331 calls (4 empty on interleaved-vigenere, 4 cut-offs at 65,536), all
  recovered. X2 gate passed (6 runs, 3 tasks); X2 api_plain on those tasks x 3: interleaved-vigenere
  0/3 (full 3/3), session-window-debug 0/3 (1/3), cargo 0/3 (0/3, no events in plain). On the two
  tasks where events fire in both arms, every plain session ended in an error after five failed
  attempts in a row (0/6 vs 6/6 ended normally). Run-level pass difference over the three tasks
  +0.444 [0.333, 0.667]. X4: no compaction, 10 KB cut in 4% of sessions, so no ablation.
  API spend USD 301.46 (stop 350); the optional 12K run (about 70) no longer fits.

## Round 10: post rebuilt around round 2 (2026-12-29)

- Post rewritten part by part on the round 2 runs (X1, X2, X5, X4; E1 as one paragraph; E3 kept as
  the tight-budget case; X3 curve added). New title "Taking Apart Google's Agent Harness: Gemini
  Needs the Loop, Not the Manual".
- analysis/why.py: parts rows for X1, X5 and X2 (run level, bootstrap over runs within task and
  arm); TB tasks are their own kind in parts (they had been pooled with SCB); new
  why_x1_tools.tsv (0 multi-agent calls in 1,143 tool calls over 58 full X1 sessions) and
  why_x2_sessions.tsv (per run: passed, ended normally, longest run of failures).
- analysis/summary.py: x_events now counts Terminal-Bench cells (their event keys differ and they
  carry no gen_calls, so TB rows were missing and the X1 full "all" row mixed TB events with SCB
  calls). X2 AUTO block added to results.md.
- Figures: parts (X1, X2, X5, E1), x2_sessions, cap_curve; cutoff_next kept.
- Correction to the round 2 summary: X1 Terminal-Bench lean passed 3 of 6, not 4 of 6 (cells:
  vigenere, mvcc, wal pass; cargo, html, session-window fail).
- Fresh readers F2: three rounds on the rendered page (docs/reviews/F2); each remembered the
  promise; fixes to scope, terms and the method note.

## Round 11: draft review D3 acted on (2026-12-29)

- 15 gaps, all fixed. Title now names the part: "Gemini Needs the Recovery Turn, Not the
  Manual". X2 leads with sessions ended normally (6/6 vs 0/6 on the two tasks where responses
  failed in both arms; 5 of 6 full sessions recovered from a failure) and per-task passes; the
  pass interval is stated as resampling runs within three fixed tasks, mostly one task.
- Under the 8K cap, two in three next calls after the recovery turn were cut again (four in five
  after a plain resend); the earlier "two in five" was wrong.
- The vigenere empties are API-side nulls (no usage at all); the likely cause, a filter on the
  request, is labelled a hypothesis (gemini-harness-bench E5 logged "blocked by content safety
  filters" on this task); results.md X2 notes updated.
- Context management moved to one sentence in the method note (counted, not removed; 8 of round
  2's 233 sessions); subtitle and README no longer list it as removed.
- summary.py c1: round 2 route-check row (X5 high vs X1 full, +0.003 [-0.001, 0.009]).
- parts figure: units on the row labels, fewer score ticks; the lead-in names the bars and colour.

## Cover, photoreal round (2026-12-29)

- Owner: photoreal cover with the Gemini sparkle and the Antigravity arch as motifs (logo exception for
  this cover only; no words, letters or numbers). analysis/cover_ai.py, gemini-nano-banana-2.1, 16:9 2K,
  one call per variant: bench, macro, flatlay, net. Spend USD 0.252 of a USD 1.00 budget outside the
  experiment cap (docs/figures/cover/ai/ledger.jsonl). Candidates and contact sheet in
  docs/figures/cover/ai/; the 2K plates stay local (gitignored). Cover A stays in the post until the
  owner picks.
- Owner picked B (macro) and the title "Taking Apart Google's Agent Harness: In agy, Gemini Leans on the Recovery Turn, Not the Manual"; swapped into PR #127 (blog 95a583b). card-B.png checks the title on a card: it wraps to two lines and is cut after "Not th...".

## Trim (2026-12-29)

- Terminal-Bench oracle check before round 2: the reference solution of each of the six tasks
  scored reward 1.0 in our Harbor setup with host networking (results/raw/tb-oracle-2026-12-29,
  deleted in the trim; no post number).
- Deleted the smoke and excluded cells (docs/trim.md); research notes moved to archive/research-post/.
