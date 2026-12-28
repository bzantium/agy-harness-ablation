# Brief

- **Topic:** an ablation study of Google's own terminal agent for Gemini, the Antigravity CLI
  (`agy` 1.6.4), on `gemini-4-neon` at thinking level high: change or remove one harness component
  at a time and measure what it does to Gemini's behaviour and results. Which parts of Google's
  reference harness carry Gemini's agentic performance?
- **Environment:** local WSL desktop (12 cores, about 16 GB, heavy jobs via `~/.local/bin/heavy`),
  Docker 29.10 (not needed so far), Google Chrome for agy's browser subagent (one headless instance
  per run, started by the runner). Gemini API key on the owner's credits, used only by the rewriting
  proxy (`bench/proxy/rewrite_proxy.py`); agy holds a placeholder key. agy plan quota (weekly Gemini
  85% remaining on 2026-12-28, floor 20%).
- **Reader:** ML and LLM researchers and engineers who build or evaluate agents. They know what a
  coding agent and a system prompt are, and may have read the previous post; they want to know what
  a vendor harness is made of and which parts matter for the model, not how to configure a tool.
- **Promise (provisional, decided by H1-H5):** most of what Google's harness sends Gemini on every
  call (an IDE-oriented system prompt, verbose tool schemas, multi-agent tools) can be removed with
  little effect on results; what carries Gemini's performance is the part that keeps the model's
  native senses in the loop (images, PDFs, video and screenshots returned as media inside tool
  results) and the loop's own policies (how a cut-off or blocked response is retried, what persists
  between sessions, what a hook enforces).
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
  - H1 (senses): removing media from tool results (images, PDFs, screenshots) lowers visual task
    scores clearly and raises steps; keeping the target image but blinding the agent's view of its
    own renders lowers them less. False if the blind arm is within repeat noise of the full arm
    (the model compensates with code, as in the chart probe).
  - H2 (prompt and schemas): stripping the IDE-oriented system sections (15,102 to 3,225 chars) and
    shortening tool descriptions (33,632 to 16,290 chars) leaves scores within noise and cuts input
    tokens per call. False if either arm loses at least 10 points of test pass rate.
  - H3 (multi-agent tools): agy rarely calls subagents or swarm unprompted, so removing those six
    tools changes scores by less than noise. False if they are called in more than a few runs and
    removal changes scores.
  - H4 (loop under a tighter budget): with the output cap lowered from 65,536 to 32,000 or 16,000,
    cut-off responses become common; agy's injected recovery turn ("keep your reasoning shorter,
    retries remaining: 3") keeps runs alive, and replacing it with a plain resend lowers scores.
    False if a plain resend does as well.
  - H5 (state between sessions): across checkpoints, what carries over is the workspace (code and a
    rules file the agent writes, injected as `<user_rules>`), not agy's HOME state (`brain/`,
    `implicit/`). False if a fresh HOME per checkpoint lowers scores beyond noise.
- **Structure:**

  | part | section | job | words |
  |---|---|---|---:|
  | ki | (opening) One chart, two harnesses' worth of eyes | hook: Gemini reads a chart under agy in 3 calls; with media stripped from tool results it writes a pixel parser and takes 9; motive: the previous post found the harness barely moves pass rate, so which of its parts are doing anything at all | 300 |
  | ki | (summary block) Key takeaways | S2, one sentence per component | 120 |
  | ki | What agy sends Gemini | the harness in one picture: system sections, 15 tools, media in tool results, subagents, the loop; how the ablation works (a proxy that rewrites agy's real requests on the API-key route); the task families, once | 450 |
  | seung | The parts that look heavy | E2 and E3: system prompt, tool schemas, multi-agent tools removed; scores vs tokens; why (the model's coding prior does not need the IDE manual) | 600 |
  | jeon (core) | Gemini's eyes are in the tool results | E1: blind, feedback-blind, low resolution, browser off; transcript excerpts of compensation; main figure | 850 |
  | jeon | The loop decides what a failure costs | E4: output cap and the recovery turn; fault-injection map (429, 503, 500, cut-off, safety block) | 500 |
  | jeon | Rules in the prompt, rules in the loop | folds in the guardrails study: the same rules held for Gemini and not for Claude; hooks held for both; session state lives in rules files | 400 |
  | gyeol | What this means | for harness builders, model builders and benchmark makers; "my read is" framing | 450 |
  | ending | Further reading, repo line | | 80 |

- **One post or a series:** one post.
- **Title candidates:** (1) "Taking Apart Google's Agent Harness: What Actually Carries Gemini"
  (recommended); (2) "Ablating Antigravity: Which Parts of Gemini's Own Harness Matter";
  (3) "Gemini Works Through Its Eyes, Not Its Manual: An Ablation of the Antigravity CLI" (claim; only
  if H1 and H2 hold); (4) "One Component at a Time: An Ablation Study of the Antigravity CLI".
- **Cover idea:** a cutaway of a machine on a workbench with its parts laid out in a row beside it:
  most parts (a thick manual, a coil of spare cables, a stack of extra gears) set aside while the
  machine still runs, and two small parts (a lens and a governor) that, when lifted out, leave it
  stalled. No words, no numbers; palette unlike the last two covers.
- **Out of scope:** comparing agy with other harnesses (the previous post); other models; the IDE,
  desktop app and cloud modes; MCP servers and plugins beyond the built-in browser subagent; plan
  pricing; a security evaluation (the guardrails section reuses existing results only); rewriting
  agy itself (only its requests and its config are changed).
- **Companion repo:** working name `agy-harness-ablation` (~/project/agy-harness-ablation), local
  only until Gate A.
- **Published:** not yet; **Announced:** not yet
- **Going public:** not yet

## Gate A

- **Approved:** not yet
- **Compute cap:** not yet
