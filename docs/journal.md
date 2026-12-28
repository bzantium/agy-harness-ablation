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
