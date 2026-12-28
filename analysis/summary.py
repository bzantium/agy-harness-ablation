"""Raw run JSON -> results/*.tsv -> the AUTO tables in docs/results.md. Nothing is typed by hand.

    python analysis/summary.py results/raw/<RUN_TAG> [results/raw/<RUN_TAG2> ...]

Each table is a function in TABLES that reads the raw files and returns (header, rows). The rows
carry a ``source`` column (run tag and file) so every number traces to a run. docs/results.md
holds each table between ``<!-- AUTO:<name> -->`` and ``<!-- /AUTO:<name> -->``; a rerun replaces
exactly that block and leaves the hand-written text around it.
"""
from __future__ import annotations

import csv
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
DOC = os.path.join(ROOT, "docs", "results.md")


def runs(dirs):
    """Yield (run_tag, relative file, data) for every JSON file under the given run folders."""
    for d in dirs:
        tag = os.path.basename(os.path.normpath(d))
        for p in sorted(glob.glob(os.path.join(d, "**", "*.json"), recursive=True)):
            with open(p) as f:
                yield tag, os.path.relpath(p, d), json.load(f)


# ------------------------------------------------------------------------- tables (edit these)
import random
import statistics as st

B = 4000          # bootstrap resamples
SEED = 20261228


def cells(dirs, exp=None):
    """Counted cells (not failed), one dict per cell with the fields the tables use."""
    out = []
    for tag, rel, d in runs(dirs):
        r = d.get("_run", {})
        if d.get("failed") or "exp" not in r or "/artifacts/" in "/" + rel:
            continue
        if exp and r["exp"] not in exp:
            continue
        if "checkpoints" in d:  # F2: sum over checkpoints
            cps = d["checkpoints"]
            s = [c.get("stream") or {} for c in cps]
            px = [c.get("proxy") or {} for c in cps]
            c = {"kind": "scb", "score": d["score"], "wall_s": sum(c.get("wall_s", 0) for c in cps),
                 "usd_eq": sum(x.get("usd_eq", 0) for x in s), "usd": sum(x.get("usd", 0) for x in px),
                 "steps": sum(x.get("steps", 0) for x in s), "subagent_calls": sum(x.get("subagent_calls", 0) for x in s),
                 "own_media_reads": 0, "denied_media": 0, "calls": sum(x.get("calls", 0) for x in px),
                 "input_per_call": [v for x in px for v in x.get("input_per_call", [])],
                 "first_step_input": (s[0] or {}).get("first_step_input"),
                 "finish": [f for x in px for f in x.get("finish", [])], "cps": cps}
        else:
            s, px = d.get("stream") or {}, d.get("proxy") or {}
            kind = "chart" if r["task"].startswith("f1_chart") else "page"
            c = {"kind": kind, "score": d.get("score") or 0.0, "ssim": (d.get("grade") or {}).get("ssim"),
                 "wall_s": d.get("wall_s"), "usd_eq": s.get("usd_eq", 0), "usd": px.get("usd", 0),
                 "steps": s.get("steps", 0), "subagent_calls": s.get("subagent_calls", 0),
                 "own_media_reads": s.get("own_media_reads", 0), "target_reads": s.get("target_reads", 0),
                 "denied_media": s.get("denied_media", 0), "denied_screenshot": s.get("denied_screenshot", 0),
                 "calls": px.get("calls", 0), "input_per_call": px.get("input_per_call", []),
                 "first_step_input": s.get("first_step_input"), "finish": px.get("finish", []), "grade": d.get("grade")}
        c.update(exp=r["exp"], task=r["task"], arm=r["arm"], rep=r["rep"], route=r["route"], source=f"{tag}/{rel}")
        out.append(c)
    return out


def per_task(cs, arm, metric="score"):
    """task -> median over repeats."""
    by = {}
    for c in cs:
        if c["arm"] == arm and c.get(metric) is not None:
            by.setdefault(c["task"], []).append(c[metric])
    return {t: st.median(v) for t, v in by.items()}


def paired(cs, arm, base, metric="score", tasks=None):
    """Median-over-repeats paired difference arm - base per task; mean over tasks; bootstrap CI over tasks."""
    a, b = per_task(cs, arm, metric), per_task(cs, base, metric)
    ts = sorted(t for t in a if t in b and (tasks is None or t in tasks))
    if not ts:
        return None
    diffs = [a[t] - b[t] for t in ts]
    rng = random.Random(SEED)
    boots = sorted(st.mean(rng.choice(diffs) for _ in diffs) for _ in range(B))
    return {"n_tasks": len(ts), "base": round(st.mean(b[t] for t in ts), 3), "arm": round(st.mean(a[t] for t in ts), 3),
            "diff": round(st.mean(diffs), 3), "lo": round(boots[int(0.025 * B)], 3), "hi": round(boots[int(0.975 * B) - 1], 3)}


def noise(cs, arm, metric="score"):
    """Median over tasks of the within-arm range across repeats (needs 2+ repeats)."""
    by = {}
    for c in cs:
        if c["arm"] == arm:
            by.setdefault(c["task"], []).append(c[metric])
    rs = [max(v) - min(v) for v in by.values() if len(v) > 1]
    return round(st.median(rs), 3) if rs else ""


def _cmp_rows(cs, pairs, groups):
    rows = []
    for gname, kinds in groups:
        sub = [c for c in cs if c["kind"] in kinds]
        for arm, base in pairs:
            for metric in ("score", "ssim") if "chart" in kinds and len(kinds) == 1 else ("score",):
                r = paired(sub, arm, base, metric)
                if r:
                    n_rep = max((c["rep"] for c in sub if c["arm"] == arm), default=0)
                    rows.append([gname, metric, base, arm, r["n_tasks"], n_rep, r["base"], r["arm"], r["diff"],
                                 f"[{r['lo']}, {r['hi']}]", noise(sub, base, metric)])
    return rows


CMP_HEADER = ["tasks", "metric", "base_arm", "arm", "n_tasks", "reps", "base_mean", "arm_mean", "diff", "ci95", "base_noise"]


def e1(dirs):
    cs = cells(dirs, {"E1"})
    pairs = [("plan_feedback_blind", "plan_full"), ("plan_blind", "plan_full")]
    return CMP_HEADER, _cmp_rows(cs, pairs, [("charts", {"chart"}), ("pages", {"page"}), ("all F1", {"chart", "page"})])


def e1_behavior(dirs):
    cs = cells(dirs, {"E1", "E1b"})
    header = ["arm", "kind", "runs", "looks_at_own_render", "own_media_reads", "refused_media_reads",
              "refused_screenshots", "browser_subagent_runs", "steps", "usd_eq", "wall_s"]
    rows = []
    for arm in ("plan_full", "plan_feedback_blind", "plan_blind", "plan_nobrowser"):
        for kind in ("chart", "page"):
            sub = [c for c in cs if c["arm"] == arm and c["kind"] == kind]
            if not sub:
                continue
            m = lambda k: round(st.mean(c.get(k) or 0 for c in sub), 2)
            rows.append([arm, kind, len(sub), sum(1 for c in sub if c["own_media_reads"] > 0),
                         m("own_media_reads"), m("denied_media"), m("denied_screenshot"),
                         sum(1 for c in sub if c["subagent_calls"] > 0), m("steps"), m("usd_eq"), m("wall_s")])
    return header, rows


def e1b(dirs):
    cs = cells(dirs, {"E1", "E1b"})
    cs = [c for c in cs if c["kind"] == "page"]
    return CMP_HEADER, _cmp_rows(cs, [("plan_nobrowser", "plan_full")], [("pages", {"page"})])


def e2(dirs):
    cs = cells(dirs, {"E2"})
    rows = _cmp_rows(cs, [("api_all_lean", "api_full")], [("charts", {"chart"}), ("F2 (SCB)", {"scb"})])
    return CMP_HEADER, rows


def e2_tokens(dirs):
    cs = cells(dirs, {"E2"})
    header = ["arm", "kind", "runs", "first_call_input_tokens", "median_input_per_call", "calls_per_run", "subagent_runs", "usd_per_run"]
    rows = []
    for arm in ("api_full", "api_all_lean"):
        for kind in ("chart", "scb"):
            sub = [c for c in cs if c["arm"] == arm and c["kind"] == kind]
            if not sub:
                continue
            ipc = [v for c in sub for v in c["input_per_call"]]
            first = [c["input_per_call"][0] for c in sub if c["input_per_call"]]
            rows.append([arm, kind, len(sub), round(st.median(first)) if first else "", round(st.median(ipc)) if ipc else "",
                         round(st.mean(c["calls"] for c in sub), 1), sum(1 for c in sub if c["subagent_calls"]),
                         round(st.mean(c["usd"] for c in sub), 3)])
    return header, rows


def e3(dirs):
    """Per cut-off event (finish MAX_TOKENS) in the capped arms: what the next call did."""
    cs = cells(dirs, {"E3"})
    header = ["arm", "checkpoint_sessions", "cutoff_events", "next_call_ok", "next_call_cut_again", "sessions_ended_ok",
              "pass_fraction", "usd_per_problem"]
    rows = []
    for arm in ("api_cap8k", "api_cap8k_plain"):
        sub = [c for c in cs if c["arm"] == arm]
        if not sub:
            continue
        ev = ok = again = sess = sess_ok = 0
        for c in sub:
            for cp in c["cps"]:
                sess += 1
                fin = (cp.get("proxy") or {}).get("finish", [])
                for i, f in enumerate(fin[:-1]):
                    if f == "MAX_TOKENS":
                        ev += 1
                        ok += fin[i + 1] != "MAX_TOKENS"
                        again += fin[i + 1] == "MAX_TOKENS"
                sess_ok += (cp.get("stream") or {}).get("status") == "SUCCESS"
        rows.append([arm, sess, ev, ok, again, sess_ok, round(st.mean(c["score"] for c in sub), 3),
                     round(st.mean(c["usd"] for c in sub), 2)])
    return header, rows


def e7(dirs):
    cs = cells(dirs, {"E7"})
    return CMP_HEADER, _cmp_rows(cs, [("plan_low", "plan_full")], [("F2 (SCB)", {"scb"})])


def c1(dirs):
    """Route check: plan full vs API full on the same tasks (different experiments, same prompt)."""
    cs = [c for c in cells(dirs, {"E1", "E7", "E2"}) if c["arm"] in ("plan_full", "api_full")]
    rows = []
    for gname, kind in (("charts", "chart"), ("F2 (SCB)", "scb")):
        sub = [c for c in cs if c["kind"] == kind]
        r = paired(sub, "api_full", "plan_full")
        if r:
            pu = st.mean(c["usd_eq"] for c in sub if c["arm"] == "plan_full")
            au = st.mean(c["usd_eq"] for c in sub if c["arm"] == "api_full")
            rows.append([gname, r["n_tasks"], r["base"], r["arm"], r["diff"], f"[{r['lo']}, {r['hi']}]",
                         round(pu, 3), round(au, 3)])
    return ["tasks", "n_tasks", "plan_full_mean", "api_full_mean", "diff", "ci95", "plan_usd_eq_per_run", "api_usd_eq_per_run"], rows


def cells_table(dirs):
    header = ["exp", "task", "arm", "rep", "route", "score", "ssim", "steps", "own_media_reads", "refused_media",
              "subagent_calls", "usd_eq", "usd_api", "wall_s", "source"]
    rows = [[c["exp"], c["task"], c["arm"], c["rep"], c["route"], c["score"], c.get("ssim", ""), c["steps"],
             c["own_media_reads"], c["denied_media"], c["subagent_calls"], round(c["usd_eq"], 3), round(c["usd"], 3),
             round(c["wall_s"] or 0), c["source"]] for c in cells(dirs)]
    return header, sorted(rows)


def spend(dirs):
    cs = cells(dirs)
    header = ["exp", "route", "cells", "api_usd", "plan_usd_eq"]
    rows = []
    for e in sorted({c["exp"] for c in cs}):
        for route in ("plan", "api"):
            sub = [c for c in cs if c["exp"] == e and c["route"] == route]
            if sub:
                rows.append([e, route, len(sub), round(sum(c["usd"] for c in sub), 2), round(sum(c["usd_eq"] for c in sub), 2)])
    return header, rows


def failures(dirs):
    rows = [[f"{t}/{r}", d.get("error", "")[:120]] for t, r, d in runs(dirs) if d.get("failed")]
    return ["source", "error"], rows


TABLES = {"cells": cells_table, "e1": e1, "e1_behavior": e1_behavior, "e1b": e1b, "e2": e2, "e2_tokens": e2_tokens,
          "e3": e3, "e7": e7, "c1": c1, "spend": spend, "failures": failures}


# ------------------------------------------------------------------------------------ plumbing
def env(dirs):
    """results/env.tsv: provenance of every result file, from its _meta."""
    header = ["source", "git_sha", "time", "platform", "python", "versions", "env"]
    rows = []
    for tag, rel, d in runs(dirs):
        m = d.get("_meta", {})
        rows.append([f"{tag}/{rel}", m.get("git_sha", ""), m.get("time", ""), m.get("platform", ""),
                     m.get("python", ""), " ".join(f"{k}={v}" for k, v in m.get("versions", {}).items()),
                     " ".join(f"{k}={v}" for k, v in m.get("env", {}).items())])  # fmt: skip
    return header, rows


def write_tsv(name, header, rows):
    os.makedirs(RES, exist_ok=True)
    path = os.path.join(RES, f"{name}.tsv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    return path


def md_table(header, rows):
    def cell(v):
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return f"{v:,}"  # thousands with commas, ints and floats alike
        return " ".join(str(v).split()).replace("|", "\\|")  # one line, no stray column breaks
    num = [bool(rows) and all(isinstance(r[i], (int, float)) for r in rows) for i in range(len(header))]
    out = ["| " + " | ".join(header) + " |",
           "|" + "|".join("---:" if n else "---" for n in num) + "|"]  # fmt: skip
    out += ["| " + " | ".join(cell(v) for v in r) + " |" for r in rows]
    return "\n".join(out)


def refresh_docs(tables):
    if not os.path.exists(DOC):
        return []
    text = open(DOC).read()
    done = []
    for name, (header, rows) in tables.items():
        pat = re.compile(rf"(<!-- AUTO:{re.escape(name)} -->).*?(<!-- /AUTO:{re.escape(name)} -->)", re.S)
        if pat.search(text):
            table = md_table(header, rows) if rows else "(no rows)"
            text = pat.sub(lambda m: f"{m.group(1)}\n{table}\n{m.group(2)}", text)
            done.append(name)
    open(DOC, "w").write(text)
    return done


def main(dirs):
    if not dirs:
        sys.exit("usage: python analysis/summary.py results/raw/<RUN_TAG> [...]")
    tables = {name: fn(dirs) for name, fn in TABLES.items()}
    for name, (header, rows) in {**tables, "env": env(dirs)}.items():
        print("wrote", write_tsv(name, header, rows), f"({len(rows)} rows)")
    print("refreshed AUTO blocks:", ", ".join(refresh_docs(tables)) or "none")


if __name__ == "__main__":
    main(sys.argv[1:])
