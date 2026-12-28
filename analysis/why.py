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
        with open(os.path.join(TL, re.sub(r"-\d{9,}$", "", name) + ".json"), "w") as f:
            json.dump({"run": re.sub(r"-\d{9,}$", "", name), "events": ev, "hooks": hooks, "calls": calls}, f)
        n += 1
    print(f"wrote {n} timelines to {os.path.relpath(TL, ROOT)}")


def load(prefix):
    for p in sorted(glob.glob(os.path.join(TL, prefix + "*.json"))):
        yield json.load(open(p))


def arm_of(run):
    m = re.match(r"cnt-(E\w+?)-(.+)-((?:plan|api)_\w+?)(?:-cp\d)?-r(\d+)$", run)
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
    """E3: what a cut-off call holds, and what the next call does after a recovery turn or a plain resend."""
    rows = []
    for arm in ("api_cap8k", "api_cap8k_plain"):
        cut, cut_all_thought, nxt_th, nxt_ok, nxt_tool = 0, 0, [], 0, 0
        for t in load("cnt-E3-"):
            if arm_of(t["run"])[2] != arm:
                continue
            cs = sorted(t["calls"], key=lambda c: c["i"] or 0)
            for a, b in zip(cs, cs[1:]):
                if a["finish"] != "MAX_TOKENS":
                    continue
                cut += 1
                cut_all_thought += a["text_chars"] == 0 and a["n_calls_out"] == 0
                nxt_th.append(b["thoughts"]); nxt_ok += b["finish"] != "MAX_TOKENS"; nxt_tool += b["n_calls_out"] > 0
        ok = [c["thoughts"] for t in load("cnt-E3-") if arm_of(t["run"])[2] == arm for c in t["calls"] if c["finish"] == "STOP"]
        if cut:
            rows.append([arm, cut, round(cut_all_thought / cut, 2), round(st.median(nxt_th)), round(nxt_ok / cut, 2),
                         round(nxt_tool / cut, 2), round(st.median(ok)) if ok else ""])
    return ["arm", "cut_calls", "share_cut_with_no_text_or_call", "median_thoughts_next_call", "next_call_finishes",
            "next_call_makes_a_tool_call", "median_thoughts_uncut_calls"], rows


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
    write("a2_tools", *a2()); write("a3_pages", *a3()); write("a4_cutoffs", *a4())
    print("wrote results/why_*.tsv")


if __name__ == "__main__":
    main()
