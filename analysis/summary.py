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
                 "finish": [f for x in px for f in x.get("finish", [])], "cps": cps,
                 "events": _sum_events(x.get("events") for x in px),
                 "truncated_outputs": sum(x.get("truncated_outputs", 0) for x in s),
                 "compactions": sum(x.get("compactions", 0) for x in s),
                 "max_prompt_tokens": max((x.get("max_prompt_tokens", 0) for x in s), default=0)}
        else:
            s, px = d.get("stream") or {}, d.get("proxy") or {}
            kind = "tb" if r["task"].startswith("tb_") else "chart" if r["task"].startswith("f1_chart") else "page"
            g = d.get("grade") or {}
            ssim = g.get("ssim", 0.0 if g.get("note") in ("no code", "no html") else None)
            c = {"kind": kind, "score": d.get("score") or 0.0, "ssim": ssim, "status": s.get("status"),
                 "media_names": s.get("own_media_names", []),
                 "reads_target_pixels": s.get("cmd_reads_target_pixels", 0), "compares_in_code": s.get("cmd_compares_in_code", 0),
                 "wall_s": d.get("wall_s"), "usd_eq": s.get("usd_eq", 0), "usd": px.get("usd", 0),
                 "steps": s.get("steps", 0), "subagent_calls": s.get("subagent_calls", 0),
                 "own_media_reads": s.get("own_media_reads", 0), "target_reads": s.get("target_reads", 0),
                 "denied_media": s.get("denied_media", 0), "denied_screenshot": s.get("denied_screenshot", 0),
                 "calls": px.get("calls", 0), "input_per_call": px.get("input_per_call", []),
                 "first_step_input": s.get("first_step_input"), "finish": px.get("finish", []), "grade": d.get("grade"),
                 "events": _sum_events([px.get("events")]), "truncated_outputs": s.get("truncated_outputs", 0),
                 "compactions": s.get("compactions", 0), "max_prompt_tokens": s.get("max_prompt_tokens", 0)}
        c.update(exp=r["exp"], task=r["task"], arm=r["arm"], rep=r["rep"], route=r["route"], source=f"{tag}/{rel}")
        out.append(c)
    return out


def _sum_events(evs):
    out = {}
    for e in evs:
        for k, v in (e or {}).items():
            out[k] = out.get(k, 0) + v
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


def _cmp_rows(cs, pairs, groups, rule=None):
    """rule(paired result) -> verdict; default: verdict(lo, hi), the equivalence rule."""
    rule = rule or (lambda r: verdict(r["lo"], r["hi"]))
    rows = []
    for gname, kinds in groups:
        sub = [c for c in cs if c["kind"] in kinds]
        for arm, base in pairs:
            for metric in ("score", "ssim") if "chart" in kinds and len(kinds) == 1 else ("score",):
                r = paired(sub, arm, base, metric)
                if r:
                    n_rep = max((c["rep"] for c in sub if c["arm"] == arm), default=0)
                    rows.append([gname, metric, base, arm, r["n_tasks"], n_rep, r["base"], r["arm"], r["diff"],
                                 f"[{r['lo']}, {r['hi']}]", round((r["hi"] - r["lo"]) / 2, 3), noise(sub, base, metric),
                                 noise(sub, arm, metric), rule(r)])
    return rows


CMP_HEADER = ["tasks", "metric", "base_arm", "arm", "n_tasks", "reps", "base_mean", "arm_mean", "diff", "ci95", "half_width",
              "base_noise", "arm_noise", "verdict"]
MARGIN = 0.05  # plan.md decision rules: +/-0.05 visual score, +/-5 points of test pass rate


def verdict(lo, hi, margin=MARGIN):
    if -margin < lo and hi < margin:
        return "equivalent"
    if hi < 0 and (lo + hi) / 2 <= -margin:
        return "worse"
    if lo > 0 and (lo + hi) / 2 >= margin:
        return "better"
    return "inconclusive"


def verdict_noninferior(lo, diff, margin=MARGIN):
    """X5 (plan.md, review P2): low is better if the CI lies above 0 and diff >= margin, non-inferior
    if the CI's lower bound is above -margin, else inconclusive."""
    if lo > 0 and diff >= margin:
        return "better"
    if lo > -margin:
        return "non-inferior"
    return "inconclusive"


def e1(dirs):
    cs = cells(dirs, {"E1"})
    pairs = [("plan_feedback_blind", "plan_full"), ("plan_blind", "plan_full")]
    return CMP_HEADER, _cmp_rows(cs, pairs, [("charts", {"chart"}), ("pages", {"page"}), ("all F1", {"chart", "page"})])


MEDIA_CLASSES = [  # by file name; hand-checked on the names in the raw files (docs/results.md "Behavior features")
    ("diff", re.compile(r"diff|cmp|compar|overlay|residual|_vis|side|sbs", re.I)),
    ("own_render", re.compile(r"render|^out|plot|recon|check|result|screenshot|shot|^t\.png$|final", re.I)),
]


def media_class(name, inputs, kind="chart"):
    if name in inputs:
        return "input"
    if kind == "page":  # no page run ever rendered its page, so every derived image comes from the target
        return "target_crop"
    for k, rx in MEDIA_CLASSES:
        if rx.search(name):
            return k
    return "target_crop"  # crops and zooms of the target (crop_*, zoom_*, target_*, page section crops)


def task_inputs(task):
    d = os.path.join(ROOT, "bench", "tasks", task, "repo")
    return set(os.listdir(d)) if os.path.isdir(d) else set()


def e1_behavior(dirs):
    """Per run means. Reads are attempts (a refused read still counts); refused = denied by the hook."""
    cs = cells(dirs, {"E1", "E1b"})
    header = ["arm", "kind", "runs", "reads_own_render", "reads_diff_image", "reads_target_crop", "refused_media_reads",
              "cmds_reading_target_pixels", "cmds_comparing_in_code", "steps", "usd_eq"]
    rows = []
    for arm in ("plan_full", "plan_feedback_blind", "plan_blind", "plan_nobrowser"):
        for kind in ("chart", "page"):
            sub = [c for c in cs if c["arm"] == arm and c["kind"] == kind]
            if not sub:
                continue
            cnt = {k: 0 for k in ("own_render", "diff", "target_crop", "input")}
            for c in sub:
                for n in c["media_names"]:
                    cnt[media_class(n, task_inputs(c["task"]), kind)] += 1
            m = lambda k: round(st.mean(c.get(k) or 0 for c in sub), 2)
            rows.append([arm, kind, len(sub), round(cnt["own_render"] / len(sub), 2), round(cnt["diff"] / len(sub), 2),
                         round(cnt["target_crop"] / len(sub), 2), m("denied_media"), m("reads_target_pixels"),
                         m("compares_in_code"), m("steps"), m("usd_eq")])
    return header, rows


def e1_probes(dirs):
    """Paired differences of the compensation counts (charts): does refusing a look raise measuring?"""
    cs = [c for c in cells(dirs, {"E1"}) if c["kind"] == "chart"]
    rows = []
    for metric in ("reads_target_pixels", "compares_in_code", "steps", "usd_eq"):
        for arm in ("plan_feedback_blind", "plan_blind"):
            r = paired(cs, arm, "plan_full", metric)
            if r:
                rows.append([metric, arm, r["n_tasks"], r["base"], r["arm"], r["diff"], f"[{r['lo']}, {r['hi']}]"])
    return ["metric", "arm_vs_plan_full", "n_tasks", "full_mean", "arm_mean", "diff", "ci95"], rows


def agent_failures(dirs):
    """Runs where agy itself ended in an error (timeout, retries exhausted); scored as they ended."""
    rows = []
    for c in cells(dirs):
        if c["kind"] == "scb":
            for cp in c["cps"]:
                st_ = (cp.get("stream") or {}).get("status")
                if st_ != "SUCCESS":
                    rows.append([c["exp"], c["task"], c["arm"], c["rep"], f"cp{cp['cp']}", st_, cp.get("rc"), c["source"]])
        elif c.get("status") != "SUCCESS":
            rows.append([c["exp"], c["task"], c["arm"], c["rep"], "", c.get("status"), "", c["source"]])
    return ["exp", "task", "arm", "rep", "checkpoint", "agy_status", "rc", "source"], sorted(rows, key=str)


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


def _events(cps):
    """Cut-off events per checkpoint session: (next call usable, first cut of its chain)."""
    out = []
    for cp in cps:
        fin = (cp.get("proxy") or {}).get("finish", [])
        for i, f in enumerate(fin[:-1]):
            if f == "MAX_TOKENS":
                out.append((fin[i + 1] != "MAX_TOKENS", i == 0 or fin[i - 1] != "MAX_TOKENS"))
    return out


def _clustered(sessions_a, sessions_b, first_only=False):
    """Bootstrap over checkpoint sessions (clusters) of P(next call usable | cut), arm a minus arm b."""
    def rate(ss):
        ev = [e for s_ in ss for e in s_ if (e[1] or not first_only)]
        return sum(e[0] for e in ev) / len(ev) if ev else None
    ra, rb = rate(sessions_a), rate(sessions_b)
    if ra is None or rb is None:
        return None
    rng = random.Random(SEED)
    boots = []
    for _ in range(B):
        a = rate([rng.choice(sessions_a) for _ in sessions_a]); b = rate([rng.choice(sessions_b) for _ in sessions_b])
        if a is not None and b is not None:
            boots.append(a - b)
    boots.sort()
    return round(ra, 3), round(rb, 3), round(ra - rb, 3), f"[{round(boots[int(0.025 * len(boots))], 3)}, {round(boots[int(0.975 * len(boots)) - 1], 3)}]"


def e3(dirs):
    """H4 by its own unit: per cut-off event, P(next call usable), recovery turn vs plain resend,
    bootstrap over checkpoint sessions; plus sessions that ended normally and the pass fraction."""
    cs = cells(dirs, {"E3"})
    by = {a: [c for c in cs if c["arm"] == a] for a in ("api_cap8k", "api_cap8k_plain")}
    if not all(by.values()):
        return ["note"], []
    sess = {a: [_events([cp]) for c in v for cp in c["cps"]] for a, v in by.items()}
    rows = []
    for label, first in (("every cut", False), ("first cut of a chain", True)):
        r = _clustered(sess["api_cap8k"], sess["api_cap8k_plain"], first)
        if r:
            rows.append([label, sum(len(x) for x in sess["api_cap8k"]), sum(len(x) for x in sess["api_cap8k_plain"]), *r])
    surv = {a: (sum((cp.get("stream") or {}).get("status") == "SUCCESS" for c in v for cp in c["cps"]),
                sum(len(c["cps"]) for c in v)) for a, v in by.items()}
    rows.append(["sessions ended normally", surv["api_cap8k"][1], surv["api_cap8k_plain"][1],
                 f"{surv['api_cap8k'][0]}/{surv['api_cap8k'][1]}", f"{surv['api_cap8k_plain'][0]}/{surv['api_cap8k_plain'][1]}", "", ""])
    r = paired(cs, "api_cap8k", "api_cap8k_plain")
    if r:
        rows.append(["pass fraction (per problem)", r["n_tasks"], r["n_tasks"], r["arm"], r["base"], r["diff"], f"[{r['lo']}, {r['hi']}]"])
    return ["measure", "n_recovery", "n_plain", "recovery_turn", "plain_resend", "diff", "ci95"], rows


def f2_problems(dirs):
    """Per problem and checkpoint: tests passed / total, every F2 arm, one column per repeat."""
    rows = []
    for c in [c for c in cells(dirs, {"E2", "E3", "E4", "E7", "X1", "X5"}) if c["kind"] == "scb"]:
        rows.append([c["exp"], c["task"], c["arm"], c["rep"], " ".join(f"{cp['passed']}/{cp['total']}" for cp in c["cps"]),
                     round(c["score"], 3), " ".join(str(((cp.get("proxy") or {}).get("finish") or []).count("MAX_TOKENS")) for cp in c["cps"]) if c["route"] == "api" else ""])
    return ["exp", "task", "arm", "rep", "passed_per_cp", "score", "cutoffs_per_cp"], sorted(rows)


def natural_cutoffs(dirs):
    """Output-budget cut-offs at agy's default cap (65,536) in every API-route run that had no cap."""
    rows = []
    for c in cells(dirs, {"E2", "E4"}):
        rows.append([c["exp"], c["arm"], c["calls"], c["finish"].count("MAX_TOKENS"), c["finish"].count("SAFETY")])
    agg = {}
    for e, a, n, m, sft in rows:
        k = (e, a); x = agg.setdefault(k, [0, 0, 0, 0]); x[0] += 1; x[1] += n; x[2] += m; x[3] += sft
    return ["exp", "arm", "runs", "calls", "max_tokens", "safety"], [[*k, *v] for k, v in sorted(agg.items())]


def x1(dirs):
    """X1 prompt ballast, F2 round 2: all-lean vs full, equivalence rule (95% CI inside +/-0.05)."""
    cs = cells(dirs, {"X1"})
    return CMP_HEADER, _cmp_rows(cs, [("api_all_lean", "api_full")], [("F2 (SCB)", {"scb"})])


def x5(dirs):
    """X5 thinking level, F2 round 2: low minus high (plan route), non-inferiority rule."""
    cs = cells(dirs, {"X5"})
    return CMP_HEADER, _cmp_rows(cs, [("plan_low", "plan_full")], [("F2 (SCB)", {"scb"})],
                                 rule=lambda r: verdict_noninferior(r["lo"], r["diff"]))


EVENT_KEYS = ["max_tokens", "safety", "empty", "upstream_error", "http_429", "http_503", "http_5xx_other"]


def _tb_events(c):
    """A cell's events under the x_events keys. Terminal-Bench cells (bench/tb/run_tb.py) count
    their own: cutoff, empty, safety, http_error, recovery_turns_sent, and no gen_calls."""
    e = c["events"] or {}
    if c["kind"] != "tb":
        return e
    return {"gen_calls": c["calls"], "max_tokens": e.get("cutoff", 0), "safety": e.get("safety", 0),
            "empty": e.get("empty", 0), "http_5xx_other": e.get("http_error", 0),
            "recovery_turns_new": e.get("recovery_turns_sent", 0)}


def x_events(dirs):
    """Natural events per 100 model calls on the API route (agy's default output cap), by arm and
    task, plus an all-tasks row per arm. Injected faults (E4) and capped arms (E3) are left out."""
    cs = [c for c in cells(dirs, {"E2", "X1", "X2"}) if c["route"] == "api"]
    header = ["exp", "arm", "task", "runs", "calls", "events", *[f"{k}_per100" for k in EVENT_KEYS],
              "recovery_turns_per100", "events_per100"]
    rows = []
    groups = sorted({(c["exp"], c["arm"]) for c in cs})
    for e, arm in groups:
        sub = [c for c in cs if c["exp"] == e and c["arm"] == arm]
        for task in sorted({c["task"] for c in sub}) + ["all"]:
            g = [c for c in sub if task in ("all", c["task"])]
            ev = _sum_events(_tb_events(c) for c in g)
            n = ev.get("gen_calls", 0)
            if not n:
                continue
            tot = sum(ev.get(k, 0) for k in EVENT_KEYS)
            per = lambda v: round(100 * v / n, 2)
            rows.append([e, arm, task, len(g), n, tot, *[per(ev.get(k, 0)) for k in EVENT_KEYS],
                         per(ev.get("recovery_turns_new", 0)), per(tot)])
    return header, rows


def x4_context(dirs):
    """X4, agy's context management in every session: run_command outputs cut at about 10 KB,
    history compactions, and the largest prompt; the ablation runs only if one fires in >= 10% of
    sessions (a session = one agy run: an F1 cell or one F2 checkpoint)."""
    header = ["exp", "arm", "sessions", "truncated_outputs", "sessions_with_truncation", "compactions",
              "sessions_with_compaction", "max_prompt_tokens"]
    rows = []
    cs = cells(dirs)
    for e, arm in sorted({(c["exp"], c["arm"]) for c in cs}):
        sess = []
        for c in cs:
            if c["exp"] == e and c["arm"] == arm:
                sess += [cp.get("stream") or {} for cp in c["cps"]] if c["kind"] == "scb" else [
                    {k: c[k] for k in ("truncated_outputs", "compactions", "max_prompt_tokens")}]
        rows.append([e, arm, len(sess), sum(x.get("truncated_outputs", 0) for x in sess),
                     sum(1 for x in sess if x.get("truncated_outputs")), sum(x.get("compactions", 0) for x in sess),
                     sum(1 for x in sess if x.get("compactions")), max((x.get("max_prompt_tokens", 0) for x in sess), default=0)])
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
    # Round 2: X5 high (plan route) vs X1 full (API route) on the 10 F2 problems, checkpoints 1 to 4.
    sub = [c for c in cells(dirs, {"X5", "X1"}) if c["kind"] == "scb" and
           (c["exp"], c["arm"]) in (("X5", "plan_full"), ("X1", "api_full"))]
    r = paired(sub, "api_full", "plan_full")
    if r:
        pu = st.mean(c["usd_eq"] for c in sub if c["arm"] == "plan_full")
        au = st.mean(c["usd_eq"] for c in sub if c["arm"] == "api_full")
        rows.append(["F2 round 2 (SCB, X5 high vs X1 full)", r["n_tasks"], r["base"], r["arm"], r["diff"],
                     f"[{r['lo']}, {r['hi']}]", round(pu, 3), round(au, 3)])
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


def x2(dirs):
    """X2: Terminal-Bench tasks where natural events fired in the full arm; full (X1 api_full) vs
    recovery turn stripped (X2 api_plain). Run-level: pass and session ended normally; bootstrap over
    runs within task (clustered by run)."""
    raw = []
    for d in dirs:
        for p in sorted(glob.glob(os.path.join(d, "X[12]__tb_*.json"))):
            j = json.load(open(p))
            if j.get("arm") in ("api_full", "api_plain"):
                raw.append(j)
    tasks = sorted({j["task"] for j in raw if j["arm"] == "api_plain"})
    rows, by = [], {}
    for t in tasks:
        for arm in ("api_full", "api_plain"):
            g = [j for j in raw if j["task"] == t and j["arm"] == arm]
            ev = {}
            for j in g:
                for k, v in (j.get("events") or {}).items():
                    if k in ("cutoff", "empty", "safety", "http_error"):
                        ev[k] = ev.get(k, 0) + v
            ok = [int((j.get("stream") or {}).get("status") == "SUCCESS") for j in g]
            by[(t, arm)] = [(float(j["pass"]), o) for j, o in zip(g, ok)]
            rows.append([t, arm, len(g), sum(float(j["pass"]) for j in g), sum(ok),
                         " ".join(f"{k}:{v}" for k, v in sorted(ev.items())), round(sum(j["usd"] for j in g), 2)])
    rng = random.Random(SEED)
    for i, label in ((0, "pass"), (1, "session ended normally")):
        def rate(arm, samp):
            xs = [x[i] for t in tasks for x in samp[(t, arm)]]
            return sum(xs) / len(xs)
        point = rate("api_full", by) - rate("api_plain", by)
        boots = []
        for _ in range(B):
            samp = {k: [rng.choice(v) for _ in v] for k, v in by.items()}
            boots.append(rate("api_full", samp) - rate("api_plain", samp))
        boots.sort()
        rows.append([f"all ({label})", "full minus plain", sum(len(v) for v in by.values()), round(point, 3), "",
                     f"[{round(boots[int(0.025 * B)], 3)}, {round(boots[int(0.975 * B) - 1], 3)}]", ""])
    return ["task", "arm", "runs", "passed", "ended_normally", "natural_events", "usd"], rows


TABLES = {"x2": x2, "cells": cells_table, "e1": e1, "e1_behavior": e1_behavior, "e1_probes": e1_probes,
          "agent_failures": agent_failures, "f2_problems": f2_problems, "natural_cutoffs": natural_cutoffs, "e1b": e1b, "e2": e2, "e2_tokens": e2_tokens,
          "e3": e3, "e7": e7, "c1": c1, "x1": x1, "x5": x5, "x_events": x_events, "x4_context": x4_context,
          "spend": spend, "failures": failures}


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
