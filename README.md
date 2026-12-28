# Ablating the Antigravity CLI harness on Gemini

Google's terminal agent, the Antigravity CLI (`agy` 1.6.4), taken apart one component at a time on
`gemini-4-neon` at thinking level high: the system prompt, tool descriptions and multi-agent tools,
the loop's handling of cut-off responses, the thinking level, and the agent's view of its own
renders. Removing the prompt and tool bulk made no difference we could detect at this scale; the
loop's recovery turn after a cut-off is the part that mattered once the output budget was tight.
The story is in [the blog post](https://bzantium.github.io/posts/agy-harness-ablation/). This is an
experiment repo, not a library or a patched agy.

## Results at a glance

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/figures/parts-dark.png"><img alt="Removing the prompt sections, tool text and multi-agent tools changed scores by nothing we could detect and cut cost about a tenth; replacing the recovery turn with a plain resend under an 8K output cap lost 0.28 of the tests passed." src="docs/figures/parts.png"></picture>

One row per removed part: paired change in score (left) and in cost per run (right), 95% bootstrap
intervals over tasks, agy 1.6.4 on a WSL desktop.

| part removed | tasks x repeats | score change | 95% CI | cost change |
|---|---|---:|---:|---:|
| prompt sections, tool text, multi-agent tools | 4 coding problems x 2 | 0.000 | [-0.006, 0.005] | -9% |
| recovery turn after a cut-off (8K cap) | 4 coding problems x 2 | **-0.275** | [-0.541, -0.009] | +18% |
| thinking level high to low | 4 coding problems x 2 | +0.053 | [-0.021, 0.126] | **-77%** |
| view of its own renders | 10 charts x 3 | +0.011 (SSIM) | [-0.019, 0.042] | +11% |

Coding problems are SlopCodeBench (score = share of hidden tests passed over the first three
checkpoints); charts are ChartMimic (score = render SSIM against the target). Parts that need no
request rewriting ran on agy's sign-in route with agy's own hooks; the rest went through a proxy
that rewrites agy's real requests on the API-key route, each against its own full arm. Every
number, with the run it came from, is in [docs/results.md](docs/results.md); the "why" tables are
`results/why_*.tsv` from `analysis/why.py`.

## Reproduce

The tables and figures rebuild from the committed raw cells on any CPU in under a minute:

```bash
git clone https://github.com/bzantium/agy-harness-ablation && cd agy-harness-ablation
uv sync                                                    # https://docs.astral.sh/uv/
uv run python analysis/summary.py results/raw/agy164-2026-12-28   # results/*.tsv, docs/results.md
uv run python analysis/why.py                              # results/why_*.tsv from the run timelines
uv run python analysis/plots.py                            # docs/figures/
uv run pytest -q                                           # rebuilt tables match the committed ones
```

Rerunning the agents needs agy 1.6.4 signed in with a Google account (plan route), a Gemini API key
for the proxy (`GEMINI_API_KEY`, API route), Google Chrome, and about USD 180 of API calls plus a
third of a weekly plan bucket for three repeats:

```bash
bash scripts/setup_data.sh                  # ChartMimic, Design2Code, SlopCodeBench at pinned revisions; two venvs
bash scripts/run_proxy.sh &                 # rewriting proxy on 127.0.0.1:4100
RUN_TAG=agy164-$(date +%F) bash scripts/run_all.sh
```

Arms are defined in `bench/experiments.py` and `bench/arms/`; the hook that refuses looks is
`bench/hooks/ablate_hook.py`, the request rewriting is `bench/proxy/rewrite_proxy.py`.

## Known issues

See [docs/known_issues.md](docs/known_issues.md). The page tasks (Design2Code) say nothing about
the agent's view of its own work: an environment hook refused its first browser lookup in every run
and it never used the browser subagent.

## Acknowledgments

Built on [ChartMimic](https://github.com/ChartMimic/ChartMimic) (tasks and code-trace evaluators),
[Design2Code](https://github.com/NoviScl/Design2Code) (pages) and
[SlopCodeBench](https://github.com/SprocketLab/slop-code-bench) (multi-checkpoint coding problems).
The guardrails table in `docs/guardrails_summary.md` comes from an earlier study by the same author.

## References

- [The blog post](https://bzantium.github.io/posts/agy-harness-ablation/)
- [Antigravity CLI](https://antigravity.google/)
- ChartMimic, Design2Code and SlopCodeBench as above; their data is downloaded by
  `scripts/setup_data.sh` and keeps its own licenses.

## License

MIT for the code in this repo.
