"""The "why" analyses (plan.md A1-A4) from existing runs, no new agy calls.

    .venv/bin/python analysis/why.py --extract   # run folders (~/.cache/aha-runs) -> results/raw/<tag>/timelines/
    .venv/bin/python analysis/why.py             # timelines -> results/why_*.tsv

--extract keeps only what the tables need from each run (tool name, the command or file name, hook
decision, token counts, finish reason), with home paths replaced, so the tables reproduce from the
repo alone.
"""
import argparse
import collections
import glob
import json
import os
import re
import statistics as st

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAG = os.environ.get("RUN_TAG", "agy164-2026-12-28")
RUNS = os.path.expanduser("~/.cache/aha-runs")
TL = os.path.join(ROOT, "results", "raw", TAG, "timelines")
TL2 = os.path.join(ROOT, "results", "raw", "agy164-2026-12-29", "timelines")
HOME = os.path.expanduser("~")

# What a pixel-reading command measures (first match wins); hand-checked on transcripts.
MEASURE = [
    ("text and font", re.compile(r"ImageFont|fc-list|fc-match|font|textbbox|getlength|\.ttf", re.I)),
    ("colour", re.compile(r"Counter|unique|most_common|getcolors|rgb|hex|colou?r", re.I)),
    ("position and size", re.compile(r"argwhere|np\.where|nonzero|spine|bbox|edge|row|col|\[\s*\d+\s*[,:]|x0|y0|height|width", re.I)),
]
PIX = re.compile(r"PIL|Image\.open|imread|getpixel|np\.array|numpy")
RENDERS = re.compile(r"render\w*\.png|savefig|BytesIO|plt\.|python3? plot\.py")


def redact(s):
    s = s.replace(HOME, "~")
    return re.sub(r"-home-[A-Za-z0-9_]+", "-home-USER", s)


def extract():
    os.makedirs(TL, exist_ok=True)
    n = 0
    for d in sorted(glob.glob(os.path.join(RUNS, "cnt-*"))):
        s = os.path.join(d, "stream.jsonl")
        if not os.path.exists(s):
            continue
        ev = []
        for line in open(s):
            su = json.loads(line).get("step_update") or {}
            if su.get("state") not in ("ACTIVE", "DONE"):
                continue
            if su.get("step_type") == "tool" and su["state"] == "ACTIVE":
                p = (su.get("tool_info") or {}).get("parameters", {})
                ev.append({"k": "tool", "tool": su.get("tool_name"), "cmd": redact(str(p.get("CommandLine", ""))[:4000]),
                           "path": os.path.basename(str(p.get("Path") or p.get("TargetFile") or ""))})
            elif su.get("step_type") == "agent_response" and su["state"] == "DONE":
                ev.append({"k": "resp", "usage": su.get("usage", {})})
        hooks = []
        for h in glob.glob(os.path.join(d, "home", ".gemini", "config", "hook_log*.jsonl")):
            for line in open(h):
                j = json.loads(line)
                if j.get("event") == "PreToolUse":
                    hooks.append({"tool": j.get("tool"), "media": j.get("media"), "path": j.get("path_base", ""),
                                  "deny": (j.get("out") or {}).get("decision") == "deny"})
        calls = []
        c = os.path.join(d, "calls.jsonl")
        if os.path.exists(c):
            for line in open(c):
                j = json.loads(line)
                u = j.get("usage") or {}
                calls.append({"i": j.get("call_index"), "finish": j.get("finish"), "thoughts": u.get("thoughtsTokenCount", 0),
                              "out": u.get("candidatesTokenCount", 0), "text_chars": j.get("text_chars", 0),
                              "n_calls_out": len(j.get("calls_out") or []),
                              "recovery_turns": (j.get("sent_by_agy") or {}).get("recovery_turns", 0),
                              "cap": ((j.get("sent_upstream") or {}).get("generationConfig") or {}).get("maxOutputTokens")})
        name = os.path.basename(d)
        tl = TL2 if name.startswith("cnt-X") else TL  # round 2 runs (X*) belong to the round 2 tag
        os.makedirs(tl, exist_ok=True)
        with open(os.path.join(tl, re.sub(r"-\d{9,}$", "", name) + ".json"), "w") as f:
            json.dump({"run": re.sub(r"-\d{9,}$", "", name), "events": ev, "hooks": hooks, "calls": calls}, f)
        n += 1
    print(f"wrote {n} timelines to {os.path.relpath(TL, ROOT)}")


def load(prefix):
    for p in sorted(glob.glob(os.path.join(TL, prefix + "*.json")) + glob.glob(os.path.join(TL2, prefix + "*.json"))):
        yield json.load(open(p))


def arm_of(run):
    m = re.match(r"cnt-([EX]\w+?)-(.+)-((?:plan|api)_\w+?)(?:-cp\d)?-r(\d+)$", run)
    return m.groups() if m else (None, None, None, None)


def feedback_kind(e):
    """One event's feedback kind, or None."""
    if e["k"] != "tool":
        return None
    if e["tool"] == "read_file" and re.search(r"\.(png|jpe?g)$", e["path"], re.I):
        return "looks at target" if e["path"] == "target.png" else "looks at own image"
    if e["tool"] == "run_command" and PIX.search(e["cmd"]):
        tgt = "target.png" in e["cmd"]
        if tgt and RENDERS.search(e["cmd"]):
            return "compares render to target in code"
        if tgt:
            return "measures target in code"
        return "measures own render in code"
    return None


def is_edit(e):
    return e["k"] == "tool" and e["tool"] in ("write_file", "edit_file") and e["path"] in ("plot.py", "index.html")


def a1(arms=("plan_full", "plan_feedback_blind", "plan_blind")):
    """Charts: per feedback kind, events per run, where in the run they sit (share of tool steps),
    and the share followed by an edit of plot.py within the next 3 tool steps."""
    rows, meas = [], collections.Counter()
    acc = collections.defaultdict(lambda: {"n": 0, "runs": set(), "pos": [], "edit": 0})
    runs = collections.Counter()
    for t in load("cnt-E1-f1_chart_"):
        exp, task, arm, rep = arm_of(t["run"])
        if arm not in arms:
            continue
        runs[arm] += 1
        tools = [e for e in t["events"] if e["k"] == "tool"]
        first_edit = next((i for i, e in enumerate(tools) if is_edit(e)), len(tools))
        for i, e in enumerate(tools):
            k = feedback_kind(e)
            if not k:
                continue
            a = acc[(arm, k)]
            a["n"] += 1; a["runs"].add(t["run"]); a["pos"].append("before first draft" if i < first_edit else "after")
            a["edit"] += any(is_edit(x) for x in tools[i + 1:i + 4])
            if k == "measures target in code" and arm == "plan_full":
                meas[next((name for name, rx in MEASURE if rx.search(e["cmd"])), "other")] += 1
    for (arm, k), a in sorted(acc.items()):
        before = a["pos"].count("before first draft")
        rows.append([arm, k, runs[arm], round(a["n"] / runs[arm], 1), round(before / a["n"], 2), round(a["edit"] / a["n"], 2)])
    tot = sum(meas.values())
    mrows = [[k, v, round(v / tot, 2)] for k, v in meas.most_common()]
    return (["arm", "feedback", "runs", "per_run", "share_before_first_draft", "share_followed_by_edit_within_3_steps"], rows,
            ["what plan_full's target probes measure", "commands", "share"], mrows)


def a2():
    """Tool use by arm on the API route (E2): does full ever call what all-lean lacks?"""
    lean_lacks = {"send_message", "invoke_subagent", "define_subagent", "manage_subagents", "run_workflow", "swarm"}
    rows = []
    for arm in ("api_full", "api_all_lean"):
        c = collections.Counter(); n = 0
        for t in load("cnt-E2-"):
            if arm_of(t["run"])[2] != arm:
                continue
            n += 1
            c.update(e["tool"] for e in t["events"] if e["k"] == "tool")
        tot = sum(c.values())
        rows.append([arm, n, tot, sum(v for k, v in c.items() if k in lean_lacks),
                     " ".join(f"{k}:{v}" for k, v in c.most_common())])
    return ["arm", "runs", "tool_calls", "calls_to_tools_lean_removes", "tool_mix"], rows


def prompt_tokens(u):
    """Tokens the model read on one call: new input plus the cached prefix (agy reports them apart)."""
    return (u.get("input_tokens") or 0) + (u.get("cache_read_tokens") or 0)


def a2_input():
    """E2: prompt size per call, full vs all-lean. The lean rewrite saves a fixed block on every
    call, so its share of the prompt shrinks as the conversation grows."""
    per_run, by_call = [], []
    for kind, pat in (("chart", "f1_chart"), ("scb", "-cp")):
        for arm in ("api_full", "api_all_lean"):
            runs = [[prompt_tokens(e["usage"]) for e in t["events"] if e["k"] == "resp"]
                    for t in load("cnt-E2-") if arm_of(t["run"])[2] == arm and pat in t["run"]]
            runs = [r for r in runs if r]
            if not runs:
                continue
            per_run.append([arm, kind, len(runs), round(st.median(r[0] for r in runs)),
                            round(st.mean(sum(r) for r in runs)), round(st.mean(len(r) for r in runs), 1)])
            for i in range(max(map(len, runs))):
                xs = [r[i] for r in runs if len(r) > i]
                if len(xs) >= max(3, len(runs) // 2):   # only call indices most runs reach
                    by_call.append([arm, kind, i + 1, len(xs), round(st.median(xs))])
    return (["arm", "kind", "runs", "first_call_prompt_tokens", "mean_prompt_tokens_per_run", "calls_per_run"], per_run,
            ["arm", "kind", "call", "runs", "median_prompt_tokens"], by_call)


def a3():
    """Pages: did any run try to render, and what stopped it?"""
    rows = []
    for arm in ("plan_full", "plan_feedback_blind", "plan_blind", "plan_nobrowser"):
        n = asked = refused = sub = shot = 0
        for t in load("cnt-E1"):
            exp, task, a, rep = arm_of(t["run"])
            if a != arm or "page" not in (task or ""):
                continue
            n += 1
            cmds = [e for e in t["events"] if e["k"] == "tool" and e["tool"] == "run_command"]
            asked += any(re.search(r"chrom|firefox|playwright|wkhtml", e["cmd"], re.I) for e in cmds)
            refused += any(h["deny"] and h["tool"] == "run_command" for h in t["hooks"])
            sub += any(e["k"] == "tool" and ("subagent" in (e["tool"] or "") or "chrome" in (e["tool"] or "")) for e in t["events"])
            shot += any(e["k"] == "tool" and e["tool"] == "read_file" and e["path"] not in ("target.png", "rick.jpg")
                        and "crop" not in e["path"] for e in t["events"])
        if n:
            rows.append([arm, n, asked, refused, sub])
    return ["arm", "page_runs", "runs_that_looked_for_a_browser", "runs_with_a_refused_shell_command", "runs_calling_browser_subagent"], rows


def a4():
    """E3: what a cut-off call holds, and what the next call does after a recovery turn or a plain resend.
    A cut call either spent the whole cap thinking (no output tokens) or was cut while writing
    (output tokens but no complete text or tool call: most often a tool call cut mid-arguments)."""
    rows = []
    for arm in ("api_cap8k", "api_cap8k_plain"):
        cut, thought_only, nxt = 0, 0, []
        for t in load("cnt-E3-"):
            if arm_of(t["run"])[2] != arm:
                continue
            cs = sorted(t["calls"], key=lambda c: c["i"] or 0)
            for a, b in zip(cs, cs[1:]):
                if a["finish"] != "MAX_TOKENS":
                    continue
                cut += 1
                thought_only += (a["out"] or 0) == 0
                nxt.append(b)
        if cut:
            m = lambda k: round(st.median((c[k] or 0) for c in nxt))
            rows.append([arm, cut, round(thought_only / cut, 2), m("thoughts"), m("out"),
                         round(sum((c["out"] or 0) > 0 for c in nxt) / cut, 2),
                         round(sum(c["finish"] != "MAX_TOKENS" for c in nxt) / cut, 2),
                         round(sum(c["n_calls_out"] > 0 for c in nxt) / cut, 2)])
    return ["arm", "cut_calls", "share_cut_while_thinking", "next_call_median_thoughts", "next_call_median_output",
            "next_call_writes_output", "next_call_finishes", "next_call_makes_a_tool_call"], rows


def a4_events():
    """E3, one row per cut-off call: the thinking tokens of the call after it, and whether that call finished."""
    rows = []
    for t in load("cnt-E3-"):
        exp, task, arm, rep = arm_of(t["run"])
        cs = sorted(t["calls"], key=lambda c: c["i"] or 0)
        for a, b in zip(cs, cs[1:]):
            if a["finish"] == "MAX_TOKENS":
                rows.append([arm, t["run"], a["i"], b["thoughts"], b["out"] or 0, int(b["finish"] != "MAX_TOKENS")])
    return ["arm", "run", "cut_call", "next_call_thoughts", "next_call_output", "next_call_finishes"], rows


PARTS = [  # (part removed, exp, task filter, base arm, arm, score metric); round 1 rows are the pilots
    ("prompt sections, tool text, multi-agent tools", "E2", "scb", "api_full", "api_all_lean", "score"),
    ("prompt sections, tool text, multi-agent tools", "E2", "chart", "api_full", "api_all_lean", "ssim"),
    ("recovery turn after a cut-off (8K cap)", "E3", "scb", "api_cap8k", "api_cap8k_plain", "score"),
    ("thinking level high to low", "E7", "scb", "plan_full", "plan_low", "score"),
    ("view of its own renders", "E1", "chart", "plan_full", "plan_feedback_blind", "ssim"),
    ("prompt sections, tool text, multi-agent tools", "X1", "scb", "api_full", "api_all_lean", "score"),
    ("thinking level high to low", "X5", "scb", "plan_full", "plan_low", "score"),
]


def parts():
    """One row per removed harness part: score change and cost change, arm minus base, paired per
    task (median over repeats, mean over tasks, bootstrap over tasks as in summary.py)."""
    import csv
    import random
    cells = list(csv.DictReader(open(os.path.join(ROOT, "results", "cells.tsv")), delimiter="\t"))

    def per_task(exp, kind, arm, metric):
        by = collections.defaultdict(list)
        for c in cells:
            k = ("chart" if "chart" in c["task"] else "page" if "page" in c["task"]
                 else "tb" if c["task"].startswith("tb_") else "scb")
            if c["exp"] == exp and k == kind and c["arm"] == arm and c[metric] not in ("", None):
                by[c["task"]].append(float(c[metric]))
        return {t: st.median(v) for t, v in by.items()}, max((len(v) for v in by.values()), default=0)

    def boot(xs, scale=1.0):
        rng = random.Random(20261228)
        bs = sorted(st.mean(rng.choice(xs) for _ in xs) for _ in range(4000))
        return round(st.mean(xs) * scale, 3), round(bs[100] * scale, 3), round(bs[3899] * scale, 3)

    rows = []
    for part, exp, kind, base, arm, metric in PARTS:
        a, reps = per_task(exp, kind, arm, metric)
        b, _ = per_task(exp, kind, base, metric)
        ts = sorted(set(a) & set(b))
        d, lo, hi = boot([a[t] - b[t] for t in ts])
        ua, _ = per_task(exp, kind, arm, "usd_eq")
        ub, _ = per_task(exp, kind, base, "usd_eq")
        base_cost = st.mean(ub[t] for t in ts)
        c, clo, chi = boot([ua[t] - ub[t] for t in ts], 100 / base_cost)
        rows.append([part, exp, kind, metric, base, arm, len(ts), reps, d, f"[{lo}, {hi}]",
                     round(c), f"[{round(clo)}, {round(chi)}]"])
    rows.append(x2_part(cells))
    return ["part_removed", "exp", "tasks", "metric", "base_arm", "arm", "n_tasks", "reps", "score_diff", "ci95",
            "cost_change_pct", "cost_ci95"], rows


def x2_part(cells):
    """X2 as a parts row: Terminal-Bench tasks where the stripped arm ran, run-level pass and cost,
    recovery stripped (X2 api_plain) minus full (X1 api_full). Mean over tasks of the per-task mean
    over runs; bootstrap resamples runs within each task and arm (clustered by run), as summary.x2."""
    import random
    by = collections.defaultdict(list)
    for c in cells:
        if (c["exp"], c["arm"]) in (("X1", "api_full"), ("X2", "api_plain")) and c["task"].startswith("tb_"):
            by[(c["task"], c["arm"])].append((float(c["score"] or 0), float(c["usd_eq"] or 0)))
    tasks = sorted({t for t, a in by if a == "api_plain"})

    def stat(sample):
        d = st.mean(st.mean(x[0] for x in sample[(t, "api_plain")]) - st.mean(x[0] for x in sample[(t, "api_full")]) for t in tasks)
        base = st.mean(st.mean(x[1] for x in sample[(t, "api_full")]) for t in tasks)
        c = st.mean(st.mean(x[1] for x in sample[(t, "api_plain")]) - st.mean(x[1] for x in sample[(t, "api_full")]) for t in tasks)
        return d, 100 * c / base

    rng = random.Random(20261228)
    keys = [(t, a) for t in tasks for a in ("api_full", "api_plain")]
    boots = [stat({k: [rng.choice(by[k]) for _ in by[k]] for k in keys}) for _ in range(4000)]
    d, c = stat(by)
    ds = sorted(b[0] for b in boots); cs = sorted(b[1] for b in boots)
    reps = max(len(v) for v in by.values())
    return ["recovery turn after a failed response (default cap)", "X2", "tb", "pass", "api_full", "api_plain", len(tasks),
            reps, round(d, 3), f"[{round(ds[100], 3)}, {round(ds[3899], 3)}]", round(c), f"[{round(cs[100])}, {round(cs[3899])}]"]


def x2_sessions():
    """X2 per run: passed, whether the session ended normally, and the longest run of failed
    responses in a row (cut-off or empty), from the raw cells, for the figure."""
    rows = []
    raw = os.path.join(ROOT, "results", "raw", "agy164-2026-12-29")
    for p in sorted(glob.glob(os.path.join(raw, "X1__tb_*__api_full__r*.json")) + glob.glob(os.path.join(raw, "X2__tb_*.json"))):
        j = json.load(open(p))
        fails = sorted({e["i"] for e in (j.get("proxy") or {}).get("event_detail") or [] if e.get("kind") in ("cutoff", "empty", "safety")})
        best = run = 0; prev = None
        for i in fails:
            run = run + 1 if prev is not None and i == prev + 1 else 1
            best = max(best, run); prev = i
        rows.append([j["task"], j["arm"], j["rep"], int(float(j["pass"]) > 0), int((j.get("stream") or {}).get("status") == "SUCCESS"),
                     len(fails), best, j["calls"]])
    tasks = {r[0] for r in rows if r[1] == "api_plain"}
    rows = [r for r in rows if r[0] in tasks]
    return ["task", "arm", "rep", "passed", "ended_normally", "failed_responses", "longest_failed_streak", "calls"], rows


def a2_x1():
    """Round 2 tool use (X1, both families): does the full harness ever call what all-lean lacks?"""
    lean_lacks = {"send_message", "invoke_subagent", "define_subagent", "manage_subagents", "run_workflow", "swarm"}
    rows = []
    for arm in ("api_full", "api_all_lean"):
        for fam in ("SlopCodeBench", "Terminal-Bench"):
            c = collections.Counter(); n = 0; prompts = []
            for t in load("cnt-X1-"):
                if arm_of(t["run"])[2] != arm or ("-tb_" in t["run"]) != (fam == "Terminal-Bench"):
                    continue
                n += 1
                c.update(e["tool"] for e in t["events"] if e["k"] == "tool")
                pr = [prompt_tokens(e["usage"]) for e in t["events"] if e["k"] == "resp"]
                if pr:
                    prompts.append((pr[0], sum(pr)))
            tot = sum(c.values())
            rows.append([arm, fam, n, tot, sum(v for k, v in c.items() if k in lean_lacks),
                         round(100 * c["run_command"] / tot, 1) if tot else 0,
                         round(st.median(p[0] for p in prompts)) if prompts else "",
                         round(st.mean(p[1] for p in prompts)) if prompts else "",
                         " ".join(f"{k}:{v}" for k, v in c.most_common())])
    return ["arm", "family", "sessions", "tool_calls", "calls_to_tools_lean_removes", "run_command_pct",
            "first_call_prompt_tokens", "mean_prompt_tokens_per_session", "tool_mix"], rows


def x3_counterfactual():
    """Share of default-cap calls (thinking plus output) that a smaller output cap would have cut,
    by task family, from every API-route run with no cap rewrite (E2, X1, X2 full arms)."""
    caps = [8000, 12000, 16000, 32000, 65536]
    fam = {}
    for t in list(load("cnt-E2-")) + list(load("cnt-X1-")):
        exp, task, arm, rep = arm_of(t["run"])
        if arm not in ("api_full", "api_all_lean"):
            continue
        if task.startswith("f1_"):
            continue  # chart calls: the timelines carry no thought counts for them
        k = "Terminal-Bench" if task.startswith("tb_") else "SlopCodeBench"
        fam.setdefault(k, []).extend((c["thoughts"] or 0) + (c["out"] or 0) for c in t["calls"] if c["finish"])
    rows = []
    for k, v in sorted(fam.items()):
        rows.append([k, len(v), *[round(100 * sum(x >= cap for x in v) / len(v), 1) for cap in caps]])
    return ["family", "calls", *[f"pct_at_or_over_{c}" for c in caps]], rows


def write(name, header, rows):
    with open(os.path.join(ROOT, "results", f"why_{name}.tsv"), "w") as f:
        f.write("\t".join(header) + "\n")
        for r in rows:
            f.write("\t".join(str(x) for x in r) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--extract", action="store_true")
    a = ap.parse_args()
    if a.extract:
        extract()
    h, r, mh, mr = a1()
    write("a1_feedback", h, r); write("a1_measures", mh, mr)
    write("a2_tools", *a2())
    ph, pr, ch, cr = a2_input()
    write("a2_input_per_run", ph, pr); write("a2_input_by_call", ch, cr)
    write("a3_pages", *a3()); write("a4_cutoffs", *a4()); write("a4_next_call", *a4_events())
    write("parts", *parts())
    write("x1_tools", *a2_x1())
    write("x2_sessions", *x2_sessions())
    write("x3_counterfactual", *x3_counterfactual())
    print("wrote results/why_*.tsv")


if __name__ == "__main__":
    main()
