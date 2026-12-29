# Ablating the Antigravity CLI harness on Gemini

Google's terminal agent, the Antigravity CLI (`agy` 1.6.4), taken apart one component at a time on
`gemini-4-neon` over long coding sessions: the IDE sections of the system prompt, the tool
descriptions and multi-agent tools, the loop's recovery turn after a failed response, the thinking
level, and (in a first-round chart pilot) the agent's view of its own renders. agy's context
management was counted in every session but not removed: it never reached the 10% firing bar.
Removing the prompt and tool bulk made no difference we could detect at this scale; stripping the
recovery turn, so agy resends the identical request, ended every session in an error on the two Terminal-Bench tasks where responses failed in both
arms (6 of 6, against none of 6 with the full harness). The story is in
[the blog post](https://bzantium.github.io/posts/agy-harness-ablation/). This is an experiment repo,
not a library or a patched agy.

## Results at a glance

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/figures/parts-dark.png"><img alt="Removing each harness part, against the full harness: the lean prompt and tools change the SlopCodeBench score by +0.001 (CI -0.004 to +0.006) at 7% less cost; stripping the recovery turn lowers the Terminal-Bench pass share by 0.44 (CI -0.67 to -0.33) on the three tasks where it ran; thinking level low changes the SlopCodeBench score by -0.002 (CI -0.019 to +0.011) at 72% less cost; refusing its own renders changes chart SSIM by +0.011 at 11% more cost." src="docs/figures/parts.png"></picture>

One row per removed part: change in score (left) and in cost per run (right), 95% bootstrap
intervals, agy 1.6.4 on a WSL desktop (`results/why_parts.tsv`).

| part removed | exp | tasks x repeats | score change | 95% CI | cost change |
|---|---|---|---:|---:|---:|
| IDE prompt sections, tool text, multi-agent tools | X1 | 10 SlopCodeBench problems (cp 1-4) x 1 | +0.001 | [-0.004, 0.006] | -7% |
| recovery turn after a failed response (default cap) | X2 | 3 Terminal-Bench tasks x 3 (run level) | **-0.444** (pass) | [-0.667, -0.333] | +21% |
| thinking level high to low | X5 | 10 SlopCodeBench problems (cp 1-4), high x 1, low x 2 | -0.002 | [-0.019, 0.011] | **-72%** |
| view of its own renders (round 1 pilot) | E1 | 10 ChartMimic charts x 3 | +0.011 (SSIM) | [-0.019, 0.042] | +11% |

Coding problems are SlopCodeBench (score = share of hidden tests passed, mean over checkpoints 1
to 4, one agy session per checkpoint in one workspace); Terminal-Bench 4.1.0 tasks are the six of
[gemini-harness-bench](https://bzantium.github.io/posts/gemini-harness-anatomy/)'s E5, pass or fail
per run. X2 ran only on the tasks where the full arm had natural failed responses (a gate fixed
before the runs): on interleaved-vigenere and session-window-debug every stripped session ended in
an error (0/6 against 6/6 ended normally). Decision rules were fixed before the runs
(`archive/research-post/plan.md`, "Round 2 design"). Round 1 (4 problems, charts, pages, an 8K-cap loop test E3)
stays in [docs/results.md](docs/results.md) as pilots. Parts that need no request rewriting ran on
agy's sign-in route; the rest went through a proxy that rewrites agy's real requests on the
API-key route, each against its own full arm; the full harness scored within 0.003 on the two
routes (CI -0.001 to +0.009, `results/c1.tsv`), so arms on either are comparable. Context
management, counted not removed: history summarization never fired (the largest prompt was about
190K tokens, under its 512K trigger) and command-output trimming fired in 8 of round 2's 233
sessions, under the 10% bar. Every number, with the run it came from, is in
[docs/results.md](docs/results.md); the "why" tables are `results/why_*.tsv` from
`analysis/why.py`.

## Reproduce

The tables and figures rebuild from the committed raw cells on any CPU in under a minute:

```bash
git clone https://github.com/bzantium/agy-harness-ablation && cd agy-harness-ablation
uv sync                                                    # https://docs.astral.sh/uv/
uv run python analysis/summary.py results/raw/agy164-2026-12-28 results/raw/agy164-2026-12-29  # results/*.tsv, docs/results.md
uv run python analysis/why.py                              # results/why_*.tsv from the run timelines
uv run python analysis/plots.py                            # docs/figures/
uv run pytest -q                                           # rebuilt tables match the committed ones
```

Rerunning the agents needs agy 1.6.4 signed in with a Google account (the sign-in route for E1, E7
and X5, billed to the plan quota), a Gemini API key for the proxy (`GEMINI_API_KEY`, API route for
E2 to E4, X1 and X2), Docker and Harbor for Terminal-Bench (`bench/tb/README.md`), and Google Chrome
for the round 1 page tasks. Round 2's counted runs cost about USD 160 in API calls (X1 133, X2 27)
and about USD 73 of plan quota at list price (X5); round 1 cost about USD 126 in API calls:

```bash
bash scripts/setup_data.sh                  # ChartMimic, Design2Code, SlopCodeBench at pinned revisions; two venvs
bash scripts/run_proxy.sh &                 # rewriting proxy on 127.0.0.1:4100
RUN_TAG=agy164-$(date +%F) bash scripts/lane.sh "X1 1" "X5 2"   # SlopCodeBench; arm_reps in bench/experiments.py caps each arm
python bench/tb/run_tb.py run --tasks <six tasks> --arms api_full --reps 1-3   # Terminal-Bench full; see bench/tb/README.md
```

Arms are defined in `bench/experiments.py` and `bench/arms/`; the hook that refuses looks is
`bench/hooks/ablate_hook.py`, the request rewriting is `bench/proxy/rewrite_proxy.py`.

## What's here

| post section | script | data |
|---|---|---|
| what agy sends, and how I took it apart (main figure) | `results/probe/summarize.py`, `anatomy.py`; `analysis/why.py` (`parts`), `analysis/plots.py` | `results/probe/*.tsv`, `results/why_parts.tsv` |
| the manual and the tools | `analysis/summary.py` (`x1`, `e2`, `e2_tokens`), `analysis/why.py` (`a2`, `a2_x1`) | `results/raw/agy164-2026-12-29/X1__*.json`, `results/raw/agy164-2026-12-28/E2__*.json`, timelines |
| the loop when a response fails | `analysis/summary.py` (`x2`, `x_events`, `e3`, `natural_cutoffs`), `analysis/why.py` (`x2_sessions`, `a4`, `x3_counterfactual`) | `X1__tb_*`, `X2__tb_*`, `E3__*.json`, timelines |
| the thinking level | `analysis/summary.py` (`x5`, `e7`) | `X5__*.json`, `E7__*.json` |
| the view of its own work (round 1 chart pilot) | `analysis/summary.py` (`e1`, `e1_probes`), `analysis/why.py` (`a1`) | `E1__*.json`, timelines |
| method note (route check, context management) | `analysis/summary.py` (`c1`, `x4_context`) | E1, E2, E7, X1, X5 cells; `results/probe/x4/` |
| Terminal-Bench runner | `bench/tb/run_tb.py`, `bench/tb/agent.py` | `bench/tb/README.md` |

The research notes (brief, plan, ledger, reviews, journal) are in `archive/research-post/`.

## Known issues

See [docs/known_issues.md](docs/known_issues.md). The page tasks (Design2Code) say nothing about
the agent's view of its own work: an environment hook refused its first browser lookup in every run
and it never used the browser subagent.

## Acknowledgments

Built on [ChartMimic](https://github.com/ChartMimic/ChartMimic) (tasks and code-trace evaluators),
[Design2Code](https://github.com/NoviScl/Design2Code) (pages) and
[SlopCodeBench](https://github.com/SprocketLab/slop-code-bench) (multi-checkpoint coding problems).

## References

- [The blog post](https://bzantium.github.io/posts/agy-harness-ablation/)
- [Antigravity CLI](https://antigravity.google/)
- ChartMimic, Design2Code and SlopCodeBench as above; their data is downloaded by
  `scripts/setup_data.sh` and keeps its own licenses.

## License

MIT for the code in this repo.
