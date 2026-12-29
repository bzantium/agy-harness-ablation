# Review ledger

| id | stage | kind | sev | where | claim | verified | action | status |
|---|---|---|---|---|---|---|---|---|
| P1-1 | plan | code | high | repo | feedback-blind kept the first media part by position: leaked subagent screenshots, stripped target re-reads | yes | keep media by sha256 of the target files (`keep_target`), tests for a re-read and a render-first body | done (this round) |
| P1-2 | plan | code | medium | repo | arms not frozen; the only lean run dropped 10 tools and capped output at 32K | yes | bench/arms/*.json; all-lean drops exactly the 6 multi-agent tools, no cap; sizes quoted from sent_upstream logs | done (this round) |
| P1-3 | plan | experiment | high | repo | H2/H3 rule accepted a null as "holds"; checkpoints resampled though they share a workspace | yes | equivalence rule with problems as the resampling unit; detectable difference reported after repeat 1; "inconclusive" otherwise | done (plan) |
| P1-4 | plan | experiment | high | body | E3 at 16K would see almost no cut-offs (1 of 53 probe calls over 16K); no rule for false | yes | E3 at an 8K cap, cut-off event as the unit, rule for false; injected-cut pair as a repo check | done (plan) |
| P1-5 | plan | scope | high | body | promise said loop policies carry performance; plan only tests them under a tight budget, hooks are compliance | yes | promise reworded; natural cut-off, safety and retry events counted in every full-arm run | done (brief) |
| P1-6 | plan | text | medium | body | full vs blind removes the spec too; the harness contrast is feedback-blind | yes | feedback-blind is the headline contrast, blind an upper bound; count when the agent views its own render | done (brief, plan) |
| P1-7 | plan | experiment | medium | repo | E5 tests what the probe settled at request level; estimate low | yes | E5 replaced by free request diffs and a count of unprompted rules files; `<user_rules>` arm only if rules files appear | done (plan) |
| P1-8 | plan | scope | low | repo | E1b serves one sentence, no rule | unverified | parked until the repeat-1 checkpoint | done (plan) |
| P1-9 | plan | scope | low | repo | C1 matters only if the full arm moves to the plan | unverified | run C1 only if the owner picks the plan option | done (plan) |
| P1-10 | plan | scope | low | repo | E4 repeats rerun mapped paths | unverified | probe runs plus one F2 injection, no repeats | done (plan) |
| P1-11 | plan | experiment | low | repo | E1 estimate low | unverified | recounted (USD 140) | done (plan) |
| R2-1 | owner | route | high | plan | use plan quota wherever possible, same-route pairs | verified (hook probes) | E1/E1b/E7 on plan via hooks; E2/E3 on API with own full | done (plan) |
| E1-1 | experiments | experiment | high | body | E3 core claim rests on pass fraction at 1 repeat; H4 per-event CI includes 0; no natural cut-offs | verified | clustered event CI, per-problem table, natural cut-off count (summary.py e3, f2_problems, natural_cutoffs); E3 repeats 2 and 3 running; sentence scoped to a tight budget | open (runs) |
| E1-2 | experiments | code | high | body | media reads counted crops, inputs and diffs as own renders; feedback-blind also refuses target crops | verified | e1_behavior classes (own render, diff, target crop); pages all target crops | done |
| E1-3 | experiments | text | medium | body | "measures with code instead": it measures in every arm | verified | e1_probes paired table (pixel reads +2.6 feedback-blind, +9.1 blind); regex hand-checked; reword at draft | done (draft wording pending) |
| E1-4 | experiments | text | high | body | H1 equivalence claim not granted on code-trace | verified | verdict and half-width columns; SSIM equivalent, code-trace inconclusive | done (draft wording pending) |
| E1-5 | experiments | text | medium | body | E2 and E7 overstated | verified | rule wording; f2_problems table | done (draft wording pending) |
| E1-6 | experiments | code | medium | repo | no SCB regrade, unarchived cells, backfill SHA | verified | regrade.py --kind scb; _backfill SHA; E2 F2 r1 and E7 r1 marked not regradable | done |
| E1-7 | experiments | code | low | repo | blind SSIM dropped a no-code task | unverified | SSIM 0 for no code; agent_failures table | done |
| E1-8 | experiments | scope | high | body | pages and E1b repeats 2 and 3 | unverified | rep_limit: pages and E1b at 1 repeat | done |
| E1-9 | experiments | scope | high | body | E2 chart arms | unverified | rep_limit: E2 charts at 1 repeat (API projection about 181) | done |
| E1-10 | experiments | scope | medium | body | E7 third repeat, xhigh | unverified | E7 at 2 repeats; xhigh parked | done |
| E1-11 | experiments | scope | low | repo | inject_cut repo check | unverified | not run | done |
| E1-12 | experiments | experiment | high | body | Page null is our own artifact: COMMON hook refused the first `which chromium ...` in every page run ("Starting a browser ... is disabled"), then no browser subagent call | verified (why_a3_pages.tsv, 16/16) | E1d rerun with a neutral refusal text asked of main (plan quota only); else a stated limit | closed: limitation (owner, 2026-12-29, rerun not approved) |
| D1-1 | draft | code | high | body | "about 90% of cut calls thinking-only" wrong (a4 ignored output tokens); mechanism is budget moved from thinking to writing | verified | why.py a4 rewritten (58% vs 76% cut while thinking; next call writes output 59% vs 41%) | fixing |
| D1-2 | draft | text | high | body | "checks in code, not by looking" contradicted (3.5 looks a run in full) | verified | reword with 3.5 and 22% | fixing |
| D1-3 | draft | text | medium | body | "nothing I removed mattered" breaks owner condition (a) | verified | reword with inconclusive parts | fixing |
| D1-4 | draft | text | medium | repo | thinking-level part lacks cap, repeats, unit | verified | one clause | fixing |
| D1-5 | draft | scope | medium | body | pages in three places, approved as one line | verified | one sentence in the method note | fixing |
| D1-6 | draft | text | low | repo | eleven low gaps (D1 merged.json idx 3,4,6-12,14,15) | unverified | fixed in the same pass | fixing |
| D2-1 | draft | text | high | body | takeaways rest on SSIM alone; code-trace inconclusive not named | verified | both metrics named; code-trace intervals given as inconclusive | fixing |
| D2-2 | draft | text | medium | body | takeaway 4 reads as the blind arm | verified | "refused every look at its own renders" | fixing |
| D2-3 | draft | text | medium | repo | E3 gap is 3 of 8 early stalls carried forward; sessions not independent | verified | per-problem sentence; results.md line | fixing |
| D2-4 | draft | text | low | repo | 13 low gaps (D2 merged.json) | mixed | fixed in the same pass; README cost and repeats fixed; plan rows closed | fixing |
| P2-1 | plan | experiment | high | repo | X2 rule unreachable; SAFETY count was Claude Code's | verified | count corrected; X2 staged behind an event gate | done |
| P2-2 | plan | scope | high | repo | X2 plain arm feeds no sentence unless events | verified | gated | done |
| P2-3 | plan | scope | high | repo | X3 16K and 32K below the 5% gate; budget upper bound over cap | verified | counterfactual curve; optional 12K; cap request recomputed | done |
| P2-4 | plan | experiment | medium | repo | X3 curve precision | verified | as P2-3 | done |
| P2-5 | plan | experiment | medium | repo | X5 cannot reach equivalence; no better branch | verified | non-inferiority rule with better branch; half-width 0.066 | done |
| P2-6 | plan | scope | low | repo | X1 TB lean 6 x 2 | verified | 6 x 1 | done |
| P2-7 | plan | scope | low | repo | X5 high arm near ceiling | verified | high 10 x 1 | done |
| D3-1 | draft | text | high | repo | "two in five still ran out" wrong; 64% cut again after the recovery turn (80% after plain resend) | verified | "about two in three" with the plain-resend contrast | fixing |
| D3-2 | draft | text | medium | body | title too broad: only the recovery turn was removed, pass gap mostly vigenere | verified | title names the part; X2 leads with ended normally 6/6 vs 0/6 | fixing |
| D3-3 | draft | text | medium | repo | vigenere empty responses are API-side nulls (0 tokens, no finish), not model answers | verified | stated as API-side; content filter as labelled hypothesis | fixing |
| D3-4 | draft | text | medium | body | subtitle says context management removed; it was counted only; 233 sessions is round 2 | verified | subtitle and README fixed; section folded to one sentence | fixing |
| D3-5 | draft | text | low | repo | ten low gaps (D3 merged.json idx 2,4,5,6,7,9,10,11,13,14) | mixed | fixed in the same pass; round-2 C1 row added to summary.py | fixing |
