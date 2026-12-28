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
