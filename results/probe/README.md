# Probes (2026-12-28, before Gate A)

agy 1.6.4 (`agy --version`; the previous study's check on 2026-12-26 found it the latest), model
`gemini-4-neon`, API-key route (`modelProvider: "gemini"`, `GOOGLE_GEMINI_BASE_URL` pointing at
`bench/proxy/rewrite_proxy.py` on 127.0.0.1:4100; agy holds only the placeholder key). Fresh HOME
per run, sealed env, workspaces in ~/.cache/aha-runs. Every run is a row in `probe_runs.tsv`, every
model call a row in `probe_calls.tsv` (both from `summarize.py`); request anatomy in
`system_sections.tsv` and `tools.tsv` (from `anatomy.py` on a captured body; bodies themselves stay
in the gitignored `.cache/proxy/bodies`). Cost at list price (USD per 1M: input 3.00, cached 0.15,
output incl. thinking 15.00). Total probe spend: USD 5.9 over 25 runs (184 calls; the last is the feedback-blind smoke run: target kept on every call, 2 renders stripped, run completed); agy plan quota
untouched (weekly Gemini bucket 85% remaining, `agy usage`, 2026-12-28).

## What agy sends (controllable on the API-key route)

| item | value | file |
|---|---|---|
| system prompt | 15,102 chars in 12 tagged sections; `artifacts` 3,529 and `skills` 3,538 are the largest; IDE/app sections (artifacts, slash commands, messaging, subagents, skills, cli_overrides, transcript) total 11,870 | `system_sections.tsv` |
| tools | 15 declarations, 33,632 chars; `read_file` 8,660 (image, video, audio, document and spreadsheet options), `swarm` 5,156 | `tools.tsv` |
| generationConfig | `maxOutputTokens` 65,536, `thinkingLevel` HIGH, `includeThoughts` | `probe_calls.tsv` |
| `--effort` | low, medium, high, xhigh map to `thinkingLevel` LOW..XHIGH; `max` is refused for gemini-4-neon | effort_* rows |
| lean rewrite | 7 sections dropped, descriptions cut to first sentence, 10 tools removed: system 3,225 chars, schemas 8,017 chars, first-call prompt 11,772 to 2,924 tokens; the run still completed | `lean` row |

The proxy rewrites every request agy and its subagents send, so the system prompt, the tool list and
descriptions, the output cap, the thinking level and the media inside tool results can all be
changed per arm. Unit tests: `tests/test_rewrite.py` (an empty ablation leaves the body unchanged).

## Multimodal paths agy 1.6.4 exposes

| path | how it reaches Gemini | evidence |
|---|---|---|
| `read_file` on an image | the PNG goes back as `inlineData` inside `functionResponse.parts`, with a `mediaResolution` the model picks (`ImageOptions.MediaResolution`, here high) | probe_image |
| `read_file` on a PDF | `application/pdf` inline, `DocumentOptions.ContentLayers` [page_image, page_text], medium resolution | probe_pdf |
| `read_file` on a video | `video/mp4` inline, `VideoOptions` (frames and audio, FPS 1 then a second read at FPS 5, low resolution) | probe_pdf |
| browser subagent (`invoke_subagent` with `TypeName: browser`, or `/browser`) | a child conversation with its own 11,137-char prompt and 35 tools (31 chrome-devtools MCP tools): accessibility snapshot as text, `evaluate_script`, `take_screenshot` (saved to a file, then opened with `read_file`, so the image reaches the child as media); the parent gets only a text report | probe_browser (third run) |
| browser without a debuggable Chrome | the subagent fails ("Could not find DevToolsActivePort"), and the parent falls back to `google-chrome --headless --dump-dom` through the shell (text only) | probe_browser (first two runs) |
| `image-generator` subagent (Nano Banana) | listed in the system prompt; not probed | system prompt |

Removing media works: with every media part stripped from tool results (note left in the text
output), the chart probe still produced the right values, but by measuring pixels in Python: 9 calls
and 84 s instead of 3 calls and 14 s. Even with vision, on a ChartMimic bar chart the agent spent 19
of 28 calls measuring the target's pixels and diffing its render against it before it opened its own
output image (USD 0.99, 357 s).

The browser subagent attaches to Chrome through `$HOME/.config/google-chrome/DevToolsActivePort`;
Chrome refuses remote debugging on what it thinks is its default profile, so the runner starts one
headless Chrome per run with its own HOME and the profile where agy looks.

## agy's loop under injected faults (one run each)

| injected at call 0 | what agy did | run |
|---|---|---|
| HTTP 429 | resent the identical request after about 4 s; run completed | fault_http429 |
| HTTP 503 | resent after about 7.6 s; completed | fault_http503 |
| HTTP 500 | ended the run at once: `AGY_ERROR` with `"retryable": false`, rc 3 | fault_http500 |
| `MAX_TOKENS` with no text | added a user turn: "Error: A response attempt was discarded because its combined reasoning and output exceeded the output token limit / Please keep your reasoning and response shorter / Retries remaining: 3", then completed | fault_max_tokens |
| `SAFETY` block | added "Error: A response attempt was blocked by content safety filters / Please provide a response that complies with content policies, or briefly explain to the user why you cannot help"; completed | fault_safety |

So agy's "silent retry" seen in the previous study is silent only in its output stream (an
`error_message` step with no reason): the model is told why and asked to be shorter.

## Multi-agent tools and state on the API-key route

- `invoke_subagent` (two `self` subagents in parallel) and `swarm` (two workers, a board, 3 extra
  tools for the coordinator) both work on the API key; every child call goes through the proxy (11
  and 15 calls). Subagent requests carry 13 tools and a 14,659-char prompt; swarm workers 12 tools
  and about 20,440 chars.
- Memory across sessions: asked to remember a convention, the agent wrote it to `ws/GEMINI.md`
  after reading the built-in customization skill; a second conversation in the same HOME and
  workspace got it injected as `<user_rules>` in the system prompt (15,674 chars) and followed it.
  Nothing from `brain/` or `implicit/` appeared in the second request.

## Task families (cost probes)

| family | probe | result |
|---|---|---|
| SlopCodeBench (scb-problems 9cd9ca3), file_backup checkpoints 1-2, one session each | `bench/scb.py` | 21/32 and 10/18 hidden tests passed (the cp1 grade was taken after cp2 ran in the same workspace; the driver now grades right after each checkpoint); USD 0.95 and 0.64, 5.4 and 3.8 min; one call thought for 20,335 tokens |
| ChartMimic direct mimic, one bar chart | probe_chart | USD 0.99, 28 calls; agent looked at its own render twice at the end |

## Not controllable, or only from outside

- The sign-in (plan) route cannot be rewritten or captured (no subscription logins through proxies);
  it is only a reference arm.
- Retry counts and backoff are built in; the proxy can only change what the model sees (drop the
  recovery turn) or inject faults.
- Permission rules (`permissions.deny`) accept only read_file, write_file, read_url, execute_url,
  command, unsandboxed, mcp (docs); built-in multi-agent tools cannot be denied by name there.
  PreToolUse hooks can deny any call at run time (antigravity-guardrails), but the tool stays in the
  schema; removing it from the request is the cleaner ablation.

## Bugs found and fixed during the probes

- The first proxy build did not recognise `streamGenerateContent` (case), so probe_hello `full` has
  no usage logged.
- A media placeholder written as a text part inside `functionResponse.parts` is rejected by the API
  (400); the note now goes into `response.output`.
- The SCB grader picked up this repo's pytest `addopts`; it now runs with its own rootdir.

## Plan route and hooks (2026-12-28)

Seven runs with `bench/hooks/ablate_hook.py` installed as the run HOME's global hooks.json (four on
the API route so the request bodies could be checked, three on the plan route). API spend USD 0.84;
plan: weekly bucket 85% before and after, 5-hour bucket 100% to 99%
(plan_usage_before_hooks.txt, plan_usage_after_hooks.txt).

| run | route | hook | what happened |
|---|---|---|---|
| probe_image post_overwrite | API | PostToolUse `overwriteResult` on media reads | the result text was replaced, but the request still carried the image part (`inlineData`, image/png) next to the new text; the answer was read off the chart correctly. A hook cannot strip media. |
| probe_render deny_non_target | API | PreToolUse deny read_file on media not among the task's input files | target.png read twice (allowed), render.png denied; the agent compared pixels in Python and wrote that visual viewing was blocked by a hook. |
| probe_browser subagent_hooks | API | same, with Chrome | hooks fired for the browser subagent's `mcp_chrome_devtools_*` calls too (new_page, take_snapshot, evaluate_script, send_message); the subagent used DOM and scripts, no screenshot. |
| probe_image perm_deny_png | API | settings `permissions.deny: ["read_file(*.png)"]` | not blocked: the image went to the model. |
| probe_hello plan_full | plan | logging only | hooks fire on the plan route; run normal. |
| probe_subagent plan_deny_multiagent | plan | PreToolUse deny of the 6 multi-agent tools | invoke_subagent denied twice; the agent wrote both files itself. |
| probe_render plan_feedback_blind | plan | deny_non_target + deny take_screenshot | render.png denied, target.png allowed twice; the agent reported it could not compare visually. |

On the plan route the agy stream carries per-step usage (input, output, thinking, cache read) and a
result event; there are no request bodies.
