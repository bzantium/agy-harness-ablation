# Brief

- **Topic:** an ablation study of Google's own terminal agent for Gemini, the Antigravity CLI
  (`agy` 1.6.4), on `gemini-4-neon` at thinking level high: change or remove one harness component
  at a time and measure what it does to Gemini's behaviour and results. Which parts of Google's
  reference harness carry Gemini's agentic performance?
- **Environment:** local WSL desktop (12 cores, about 16 GB, heavy jobs via `~/.local/bin/heavy`),
  Docker 29.10 (not needed so far), Google Chrome for agy's browser subagent (one headless instance
  per run, started by the runner). Gemini API key on the owner's credits, used only by the rewriting
  proxy (`bench/proxy/rewrite_proxy.py`); agy holds a placeholder key. agy plan quota (weekly Gemini
  85% remaining on 2026-12-28, floor 20%): since round 2 every arm that needs no request rewriting
  runs on the plan route with agy's own hooks (E1, E1b, E7); only E2 and E3 use the proxy, each
  with its own API full arm (docs/plan.md).
- **Reader:** ML and LLM researchers and engineers who build or evaluate agents. They know what a
  coding agent and a system prompt are, and may have read the previous post; they want to know what
  a vendor harness is made of and which parts matter for the model, not how to configure a tool.
- **Reframe (owner, 2026-12-29, second decision): the topic is the harness, not multimodal.**
  Promise: which parts of agy's harness hold Gemini up. Structure: one part per section, each with
  what removing it did and why (A1-A4): prompt, schemas and multi-agent tools (E2, no effect we
  could detect at this scale, a third of the input; never called in 35 runs); loop policy for
  cut-off responses (E3, matters under a tight output budget; final r3 effect with CI; recovery turn
  shortens the next thought); effort (E7, short); feedback channel (E1, unchanged output, about +11%
  cost; probes as spec extraction; blind one sentence; pages a one-line limitation, no rerun);
  rules in the prompt vs the loop (guardrails). C1 route check only in the method note. Core
  conclusion: what holds Gemini up is the loop, above all how it recovers a call that ran out while
  thinking, not the prompt and tool list sent on every call; a harness should supply what the model
  can't do for itself. Follow-up to the harness comparison post, linked once. E1d page rerun not
  approved. Cover idea follows the harness-parts framing (a machine taken apart on a workbench,
  the manual and spare parts set aside, one small governor part as the accent).
- **Promise (approved 2026-12-29, superseded the same day by the reframe above):** Gemini under agy checks its work by measuring the target's
  pixels in code, in every arm; refuse it every look at its own render and the output stays the
  same at this scale while it measures more and costs about 40% more. Most of what agy sends on every
  call (IDE-oriented prompt, verbose schemas, multi-agent tools) can go with no effect we could
  detect at this scale, at a third of the input tokens. The loop's cut-off policy only fires under
  a tight output budget, and there its effect is not yet settled. Hooks enforce rules the prompt
  cannot. A "why" section explains each from the transcripts.
- **Old promise (superseded 2026-12-29):** most of what Google's
  harness sends Gemini on every call (an IDE-oriented system prompt, verbose tool schemas,
  multi-agent tools) can be removed without a detectable effect on results; the part that does
  work is the one that keeps Gemini's native senses in the loop (images, PDFs and screenshots,
  including the agent's own renders, returned as media inside tool results). The loop's policies
  matter differently: they decide what a failure costs once the budget is tight (how a cut-off
  response is retried), and they enforce rules the prompt cannot (hooks held for every model where
  prompt rules did not).
- **Main question:** if you take Google's reference harness apart one component at a time, which
  removals hurt Gemini and which only save tokens?
- **Prior work:**
  - The previous post (bzantium.github.io, "The Harness Is Part of the Score", 2027-01-03) and
    its repo: same model in three harnesses; harness moved cost and behaviour, not pass rate; agy's
    prompt and tool sizes; agy never called a subagent in 216 runs. This post does not compare
    harnesses; it takes one apart.
  - HarnessTax (https://arxiv.org/abs/2612.05657, Dec 2026): 8 models in Claude Code, Codex and Pi
    on SWE-bench Lite and Terminal-Bench; five components toggled one at a time; the harness barely
    moves success and moves cost a lot; Codex subagents cost 3.0x with no gain. Not agy, not Gemini's
    reference harness, no multimodal path.
  - Agentic Harness Engineering (https://arxiv.org/abs/2604.25850): evolves seven harness component
    types; gains come from tools, middleware and memory, not the system prompt.
  - When Are Parallel Subagents Effective for Coding? (https://arxiv.org/abs/2611.33893): +1 to 5
    points at up to 3.8x cost on NL2Repo and ProgramBench; one prompt sentence recovers most of it.
  - SWE-agent (https://arxiv.org/abs/2405.15793): the agent-computer interface changes results with
    a fixed model. GameDevBench (https://arxiv.org/abs/2602.11103): visual feedback raised one
    model's score from 41.1% to 52.0%.
  - SlopCodeBench (https://arxiv.org/abs/2603.24755, https://github.com/SprocketLab/slop-code-bench):
    multi-checkpoint tasks where the agent extends its own code as the spec changes.
- **What this post adds:** the first component-level ablation of Google's own harness on Google's
  own model, done by rewriting the real requests agy sends (not a re-implementation), including the
  part no text-only harness study covers: Gemini's native multimodal tool results, and agy's loop
  policies measured by fault injection.
- **Probe results:** results/probe/README.md: what agy sends (15,102-char prompt in 12 sections, 15 tools at 33,632 chars, 65,536 output cap); multimodal paths (image, PDF and video as media in tool results; browser subagent screenshots read back as media; parent gets text only); fault map (429/503 resent, 500 fatal, cut-off and safety answered with a recovery turn); subagents and swarm work on the API key; memory across sessions is a rules file the agent writes; cost USD 0.99 per chart run, about 0.8 per SCB checkpoint. Changed the plan: browser runs need a per-run Chrome; families sized to the cost.
- **Narrative style:** 3 Explainer (the harness in one picture, then one section per component with
  its ablation), borrowing 1 Investigation for the turn (the obvious suspects, the long prompt and the
  fat schemas, turn out to be ballast), because the material is one system taken apart part by part
  and the reader leaves with a model of which parts matter and why.
- **Flow:** T5 Ki, seung, jeon, gyeol, revised for the reframe (2026-12-29): set up the harness and
  what it sends (ki) → develop by removing the parts that look heavy, prompt and tools (seung) → the
  turn: the one part that carries is the loop's recovery from a cut-off, under a tight budget; then
  thinking level and the view of its own renders, which the model does without (jeon) → what this
  says for harness, model and benchmark builders (gyeol).
  The last three posts used other flows (T3 in the previous post).
- **Summary form:** S2 Key takeaways, because the post has several transferable points (one per
  component) rather than one answer; the last three posts used a decision table, S2 and S3, so S2 is
  allowed (not all three).
- **Hypotheses** (decision rules in docs/plan.md):
  - H1 (senses, plan route): with the target image kept, refusing the agent every look at its own
    renders and screenshots (feedback-blind, done with a PreToolUse hook; the agent is told) lowers visual scores; removing all media (blind) is the upper bound, since it
    also hides the spec. False if feedback-blind is within the equivalence margin of full (the agent
    checks its work by measuring pixels instead, as in the chart probe, where 19 of 28 calls
    measured the target before it looked at its render).
  - H2 (prompt and schemas) and H3 (multi-agent tools): stripping the IDE-oriented system sections
    (15,102 to 3,225 chars), shortening tool descriptions and removing the six multi-agent tools
    (all-lean) leaves scores equivalent to full (95% CI of the paired difference inside +/-5 points
    of test pass rate, problems resampled) and cuts input tokens per call. False if all-lean is 10
    or more points lower with a CI excluding 0; "inconclusive" if the CI is wider than the margin.
  - H4 (loop under a tight budget): at an 8,000-token output cap, cut-off responses are common; after
    a cut-off, agy's recovery turn ("keep your reasoning and response shorter, retries remaining: 3")
    makes the next attempt succeed more often than a plain resend of the same conversation. False if
    per-event recovery is equal within the CI. At the default cap, natural cut-offs, safety blocks
    and retryable errors are counted in every full-arm run, to say how often the policy fires at all.
  - Session state (a checked fact, not a hypothesis after P1): what carries between SlopCodeBench
    checkpoints is the workspace and any rules file the agent writes (injected as `<user_rules>`),
    not agy's HOME state; checked from request diffs of the full-arm runs.
- **Structure** (current draft, order fixed by the reframe):

  | part | section | job | words |
  |---|---|---|---:|
  | ki | (opening) | agy's package on every call; follow-up to the harness comparison post; the question: which parts hold Gemini up | 250 |
  | ki | Key takeaways | S2, one per part | 170 |
  | ki | What agy sends, and how I took it apart | system sections, tools, media, loop; full vs arm, two setups; task families; method note (scale, C1, pages in one sentence); main figure (parts) | 500 |
  | seung | The prompt and the tools: an app that isn't running | E2, why (A2: 0 of 707 calls), prompt size per call | 350 |
  | jeon (core) | The loop: what happens when a thought runs out | E3 at an 8K cap, default cap never fires (E4 counts), why (A4: budget moves from thinking to writing), cutoff_next figure | 450 |
  | jeon | The thinking level: not needed on these problems | E7, short, no mechanism examined | 80 |
  | jeon | The view of its own work: Gemini measures instead | E1 feedback-blind, why (A1: spec extraction before the first draft), blind in half a sentence | 400 |
  | gyeol | A harness earns its keep where the model can't help itself | harness, model and benchmark builders; conclusion | 450 |
  | ending | repo line (#reproduce), Further reading | | 80 |

- **One post or a series:** one post.
- **Title candidates:** (1) "Taking Apart Google's Agent Harness: What Actually Carries Gemini"
  (recommended); (2) "Ablating Antigravity: Which Parts of Gemini's Own Harness Matter";
  (3) "Gemini Works Through Its Eyes, Not Its Manual: An Ablation of the Antigravity CLI" (claim; only
  if H1 and H2 hold); (4) "One Component at a Time: An Ablation Study of the Antigravity CLI".
- **Cover idea (2026-12-29):** a draftsman's desk: a printed chart pinned under a loupe that lies
  set aside, face down, while a pair of dividers and a steel ruler stand on the chart measuring a
  bar's height, pencil tick marks along the edge; the measuring tools carry the picture, the unused
  loupe is the accent. No words or numbers.
- **Old cover idea:** a cutaway of a machine on a workbench with its parts laid out in a row beside it:
  most parts (a thick manual, a coil of spare cables, a stack of extra gears) set aside while the
  machine still runs, and two small parts (a lens and a governor) that, when lifted out, leave it
  stalled. No words, no numbers; palette unlike the last two covers.
- **Out of scope:** comparing agy with other harnesses (the previous post); other models; the IDE,
  desktop app and cloud modes; MCP servers and plugins beyond the built-in browser subagent; plan
  pricing; a security evaluation (the guardrails section reuses existing results only); rewriting
  agy itself (only its requests and its config are changed).
- **Companion repo:** `agy-harness-ablation`, github.com/bzantium/agy-harness-ablation (private).
- **Published:** not yet; **Announced:** not yet
- **Going public:** not yet

## Gate A

- **Owner decisions, 2026-12-28 (relayed by main, "as proposed"):**
  1. Repo name `agy-harness-ablation` approved; GitHub repo private, author bzantium, no trailers;
     secret scan before the first push.
  2. Guardrails section: copy the summary table and its sources into this repo
     (docs/guardrails_summary.md, with provenance to the original run tags); do not link the private
     guardrails repo.
  3. Headless Chrome: one per page-task run, closed right after; Chrome runs in series, never more
     than one of ours at a time; autoblog's Chrome untouched.
  4. Task families F1 (ChartMimic 10 + Design2Code 4) and F2 (SlopCodeBench, 4 problems x first 3
     checkpoints) approved; the parallel-task family stays out.
  5. Use the agy plan quota wherever possible (no API charge): every arm that needs no request
     rewriting runs on the plan route; same-route rule for every comparison; weekly bucket above 20%;
     re-estimate after repeat 1; an arm moves to API only with main's OK. Plan redesigned (journal
     round 2).
- **Approved:** 2026-12-28 by the owner (relayed by main), on the revised plan-quota design (journal round 2).
- **Compute cap:** USD 240 API (stop at about USD 230); plan weekly bucket hard stop at 25% (shared with the owner's own use). Re-estimate after repeat 1 and report to main.
- **Owner decision, 2026-12-29 (relayed by main): new promise approved** (old H1 promise fell on
  the plan's rules, review E1). Conditions: (a) never "no effect"; write "no effect we could detect
  at this scale" and give the scale once (tasks, repeats, CI half-widths) in the method note;
  (b) lead with the pixel finding: Gemini measures target pixels in code in every arm (about 18
  probes a run); refusing its own render leaves the output unchanged but it probes more and cost
  rises about 40%; the lean prompt and the loop policy come after; (c) new cover idea.
  New request: a "why" section from the researcher's view, grounded only in existing transcripts
  and cell JSON (plan.md A1-A4); unmeasurable parts labelled hypotheses; no new paid runs without
  asking. API: no trim; let the repeat-3 queue finish.
- **Gate B not accepted (owner, 2026-12-29):** more experiments, designed for the topic; Phase 1
  again (plan.md "Round 2 design"). Blog PR #127 and trim PR #1 stay open for revision. No paid runs
  before Gate A. Requested: cap from USD 240 to 450.
- **Round 2 Gate A approved (owner, 2026-12-29, relayed by main):** API cap USD 360 total (stop
  about 350); the optional 12K run is not approved now (decide after X1 and X2, ask main);
  Terminal-Bench with host networking via the same temporary harbor compose patch as
  gemini-harness-bench, reverted when done, daemon.json untouched; stop if /mnt/c free space drops
  under 20 GB, rebuildable caches and outputs on /data where possible; priority X1 then X2.
  Report at the experiment checkpoint (after X1) and at Gate B. PR #127 and trim PR #1 stay open.
- **Publish date:** proposed for the second week of January 2027 (the harness post goes out 2027-01-03).
- **2026-12-29: guardrails section dropped (doesn't fit the harness-parts topic).**
