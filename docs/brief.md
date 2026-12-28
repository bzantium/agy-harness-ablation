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
- **Flow:** T5 Ki, seung, jeon, gyeol: set up the harness and what it sends (ki) → develop by
  removing the parts that look heavy (seung) → the turn: the parts that carry are the ones that let
  Gemini see and the loop's policies (jeon) → bring it together as what this means for harness and
  model builders and for evaluation (gyeol). The last three posts used other flows (T3 in the
  previous post).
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
- **Structure:**

  | part | section | job | words |
  |---|---|---|---:|
  | ki | (opening) Looking at its own work | hook: under agy Gemini rebuilds a chart, renders it and opens the render to compare; blind to its own render, it diffs pixels instead (probe and E1 transcripts); motive: the previous post found the harness barely moves pass rate, so which of its parts are doing anything at all | 300 |
  | ki | (summary block) Key takeaways | S2, one sentence per component | 120 |
  | ki | What agy sends Gemini | the harness in one picture: system sections, 15 tools, media in tool results, subagents, the loop; how the ablation works (a proxy that rewrites agy's real requests on the API-key route); the task families, once | 450 |
  | seung | The parts that look heavy | E2 and E3: system prompt, tool schemas, multi-agent tools removed; scores vs tokens; why (the model's coding prior does not need the IDE manual) | 600 |
  | jeon (core) | Gemini's eyes are in the tool results | E1: feedback-blind vs full as the headline (blind as the upper bound); how often and when the agent looks at its own render; how it compensates (pixel measuring, DOM snapshots); main figure | 850 |
  | jeon | The loop decides what a failure costs | E3: per cut-off event at an 8K cap, recovery turn vs plain resend; how often the policy fires at the default cap; E4 fault map (429, 503, 500, cut-off, safety block) | 500 |
  | jeon | Rules in the prompt, rules in the loop | folds in the guardrails study (owner, 2026-12-28): the same prompt rules held for Gemini and not for Claude; hooks held for both, whatever the model; agy's cross-session memory is itself a prompt-layer rules file | 350 |
  | gyeol | What this means | for harness builders, model builders and benchmark makers; "my read is" framing | 450 |
  | ending | Further reading, repo line | | 80 |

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
- **Publish date:** proposed for the second week of January 2027 (the harness post goes out 2027-01-03).
