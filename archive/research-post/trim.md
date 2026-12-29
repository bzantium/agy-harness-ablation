# Trim table (before going public)

Post: `_posts/2027-01-12-agy-harness-ablation.md` (blog PR #127). Links into this repo: README `#reproduce`,
`docs/results.md`. Every post number traces through `docs/results.md` AUTO tables and
`results/why_*.tsv` to `results/raw/agy164-2026-12-28/` (round 1) and `results/raw/agy164-2026-12-29/` (round 2).

| path | action | reason | size |
|---|---|---|---:|
| bench/ (agy_run, run_exp, experiments, arms, hooks, proxy, scb, tb, f1, tasks, harness) | keep | reruns every number | 1.5 MB |
| analysis/summary.py, why.py, plots.py, cover.py, regrade.py, backfill.py | keep | tables, why tables, figures, cover, regrade check, stream features in the raw cells | 92 KB |
| scripts/, tests/, uv.lock, pyproject.toml, LICENSE | keep | run path, pipeline test, secret check | 0.5 MB |
| results/*.tsv, docs/results.md, docs/known_issues.md | keep | post numbers | 0.2 MB |
| results/raw/agy164-2026-12-28/ (cells, timelines, artifacts) | keep | round 1 raw data | 6.9 MB |
| results/raw/agy164-2026-12-29/ (cells, timelines) | keep | round 2 raw data (X1, X2, X5) | 5.1 MB |
| results/probe/ (incl. x4/) | keep | the setup section's prompt and tool sizes; the context-management count | 0.25 MB |
| docs/figures/ (incl. cover candidates) | keep | post figures and cover | 1.8 MB |
| docs/brief.md, plan.md, ledger.md, journal.md, notes.md, phase.md, reviews/ | archive | research state | 0.28 MB |
| docs/trim.md | archive | this table | 3 KB |
| results/raw/smoke-2026-12-28/ | delete | round 1 smoke run, no post number | 40 KB |
| results/raw/excluded-agy164-2026-12-28/ | delete | E2 repeat 3 stopped incomplete, not counted (journal round 7) | 136 KB |
| results/raw/smoke-tb-2026-12-29/ | delete | Terminal-Bench smoke cell, no post number | 8 KB |
| results/raw/tb-oracle-2026-12-29/ | delete | Terminal-Bench oracle setup check, no post number (recorded in the journal) | 28 KB |

Before: 1428 tracked files. After: 1400 (30 deleted, this table and INDEX.md added, the rest moved or kept).
