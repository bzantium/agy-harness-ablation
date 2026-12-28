"""Collect probe runs (~/.cache/aha-runs/probe-*) into results/probe/probe_runs.tsv and a per-call
table. Cost at list price (USD per 1M tokens: input 3.00, cached input 0.15, output incl. thinking
15.00). No prompt text, no local paths."""
import csv, glob, json, os

RUNS = os.path.expanduser("~/.cache/aha-runs")
OUT = os.path.dirname(os.path.abspath(__file__))


def cost(u):
    p = u.get("promptTokenCount") or 0
    ca = u.get("cachedContentTokenCount") or 0
    o = (u.get("candidatesTokenCount") or 0) + (u.get("thoughtsTokenCount") or 0)
    return (p - ca) * 3e-6 + ca * 0.15e-6 + o * 15e-6


runs, calls = [], []
for d in sorted(glob.glob(os.path.join(RUNS, "probe-*"))):
    if not os.path.exists(os.path.join(d, "run.json")):
        continue
    r = json.load(open(os.path.join(d, "run.json")))
    cs = [json.loads(l) for l in open(os.path.join(d, "calls.jsonl"))]
    tools = {}
    for c in cs:
        for t in c.get("calls_out") or []:
            tools[t] = tools.get(t, 0) + 1
        s = c.get("sent_by_agy") or {}
        up = c.get("sent_upstream") or s
        u = c.get("usage") or {}
        calls.append({"run_id": r["run_id"], "call": c.get("call_index"), "status": c.get("status"),
                      "fault": c.get("fault", ""), "applied": ",".join(c.get("applied") or []),
                      "finish": c.get("finish"), "calls_out": ",".join(c.get("calls_out") or []),
                      "n_tools_sent": len(up.get("tool_names") or []), "system_chars_sent": up.get("system_chars"),
                      "tool_schema_chars_sent": up.get("tool_schema_chars"), "n_media": up.get("n_media_parts"),
                      "media_mime": ",".join(up.get("media_mime") or []),
                      "thinking_level": ((up.get("generationConfig") or {}).get("thinkingConfig") or {}).get("thinkingLevel"),
                      "max_output_tokens": (up.get("generationConfig") or {}).get("maxOutputTokens"),
                      "prompt_tokens": u.get("promptTokenCount"), "cached_tokens": u.get("cachedContentTokenCount"),
                      "output_tokens": u.get("candidatesTokenCount"), "thinking_tokens": u.get("thoughtsTokenCount"),
                      "cost_usd": round(cost(u), 5)})
    grade = {}
    if os.path.exists(os.path.join(d, "grade.json")):
        grade = json.load(open(os.path.join(d, "grade.json")))
    runs.append({"run_id": r["run_id"], "task": r["task"], "arm": r["arm"], "rc": r["rc"], "wall_s": r["wall_s"],
                 "n_calls": len(cs), "cost_usd": round(sum(cost(c.get("usage") or {}) for c in cs), 4),
                 "tools_called": json.dumps(tools, sort_keys=True), "ablation": json.dumps(r.get("ablation") or {}),
                 "chrome": r.get("chrome", False), "tests_passed": grade.get("passed", ""),
                 "tests_total": grade.get("total", ""), "agy_version": r.get("agy_version")})

for name, rows in (("probe_runs.tsv", runs), ("probe_calls.tsv", calls)):
    with open(os.path.join(OUT, name), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t")
        w.writeheader()
        w.writerows(rows)
print(len(runs), "runs,", len(calls), "calls, USD", round(sum(r["cost_usd"] for r in runs), 3))
