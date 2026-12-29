"""Run counted cells: one agy run (F1) or one problem's checkpoints (F2) per cell, graded, with
features from agy's stream, the hook log and (API route) the proxy log.

    python bench/run_exp.py --exp E1 --reps 1 [--tasks a,b] [--arms x,y] [--dry]
    RUN_TAG=agy164-2026-12-29 python bench/run_exp.py --exp X5 --reps 1-2   # round 2 (the default tag)

Results: results/raw/$RUN_TAG/<exp>__<task>__<arm>__r<rep>.json (skipped if it exists, so a block
can be resumed), plus the agent's final code under results/raw/$RUN_TAG/artifacts/. Order: for
each repeat, task by task, arms rotated by task index. Guards: the plan route stops when agy's
weekly Gemini bucket is under PLAN_FLOOR (checked before every plan cell); the API route stops when
the API spend of all counted tags reaches API_STOP (USD, from the proxy log).
"""
import argparse, glob, json, os, re, shutil, subprocess, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agy_run, experiments as X, harness, scb  # noqa: E402

ROOT = X.ROOT
TAG = os.environ.get("RUN_TAG", "agy164-2026-12-29")   # round 2; round 1 was agy164-2026-12-28
OUT = os.path.join(ROOT, "results", "raw", TAG)
harness.OUT = OUT
os.environ.setdefault("BENCH_PACKAGES", "pyyaml")
F1PY = os.path.join(ROOT, ".cache", "f1-venv", "bin", "python")
PLAN_FLOOR = float(os.environ.get("PLAN_FLOOR", "27"))   # hard stop is 25; keep one cell of margin
API_STOP = float(os.environ.get("API_STOP", "350"))   # round 2 cap USD 360 (archive/research-post/plan.md), all counted tags
PRICE = {"in": 3.00, "cached": 0.15, "out": 15.00}       # USD per 1M tokens, list price
MEDIA = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".pdf", ".mp4", ".mov", ".webm")
TRUNC_MARKERS = ("The tool's output was truncated", "<truncated ")   # agy's run_command output cut (X4)
TASKS = json.load(open(os.path.join(ROOT, "bench", "f1", "tasks.json")))
TASK = {t["task"]: t for t in TASKS}


def plan_bucket():
    out = subprocess.run([agy_run.AGY, "usage"], capture_output=True, text=True, timeout=90).stdout
    m = re.search(r"Weekly Limit Remaining\s+(\d+)%", out)
    return float(m.group(1)) if m else None


def api_spent():
    tot = 0.0
    if not os.path.exists(agy_run.CALLS):
        return 0.0
    for l in open(agy_run.CALLS):
        c = json.loads(l)
        if not c.get("run_id", "").startswith(("cnt-",)):
            continue
        tot += call_usd(c.get("usage") or {})
    return tot


def call_usd(u):
    i, ca = u.get("promptTokenCount", 0), u.get("cachedContentTokenCount", 0)
    o = u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0)
    return ((i - ca) * PRICE["in"] + ca * PRICE["cached"] + o * PRICE["out"]) / 1e6


def stream_features(rd):
    """What the agent did, from agy's own stream (both routes) and the hook log."""
    f = {"steps": 0, "tools": {}, "media_reads": 0, "target_reads": 0, "own_media_reads": 0,
         "subagent_calls": 0, "status": None, "usage": {}, "first_step_input": None, "errors": 0,
         # X4, agy's context management: run_command outputs cut at about 10 KB, history compactions
         # ("checkpoint" steps), and the largest prompt of any model step (input + cached tokens)
         "truncated_outputs": 0, "compactions": 0, "max_prompt_tokens": 0}
    ws_targets = {"target.png"}
    try:
        lines = [json.loads(l) for l in open(os.path.join(rd, "stream.jsonl")) if l.startswith("{")]
    except OSError:
        return f
    for e in lines:
        su = e.get("step_update") or {}
        if su.get("step_type") == "tool" and su.get("state") == "ACTIVE":
            n = su.get("tool_name") or "?"
            f["tools"][n] = f["tools"].get(n, 0) + 1
            f["steps"] += 1
            if n in ("invoke_subagent", "swarm", "run_workflow"):
                f["subagent_calls"] += 1
            prm = (su.get("tool_info") or {}).get("parameters") or {}
            p = prm.get("Path") or ""
            cmd = prm.get("CommandLine") or ""
            if n == "run_command" and cmd:
                # How the agent checks its work without looking (compensation classes; regexes
                # hand-checked on transcripts, docs/results.md "Behavior features")
                tgt = "target.png" in cmd
                pix = re.search(r"PIL|Image\.open|imread|getpixel|np\.array|numpy", cmd) is not None
                own = re.search(r"render\w*\.png|screenshot|shot\w*\.png|out\w*\.png", cmd) is not None
                renders = own or re.search(r"savefig|BytesIO|plt\.", cmd) is not None
                f["cmd_reads_target_pixels"] = f.get("cmd_reads_target_pixels", 0) + (tgt and pix)
                f["cmd_compares_in_code"] = f.get("cmd_compares_in_code", 0) + (tgt and pix and renders)
            if n == "read_file" and p.lower().endswith(MEDIA):
                f["media_reads"] += 1
                if os.path.basename(p) in ws_targets:
                    f["target_reads"] += 1
                else:
                    f["own_media_reads"] += 1
                    f.setdefault("own_media_names", []).append(os.path.basename(p))
        if su.get("step_type") == "tool" and su.get("state") == "DONE" and su.get("tool_name") == "run_command":
            out = str((su.get("tool_info") or {}).get("output") or "")
            if any(m in out for m in TRUNC_MARKERS):
                f["truncated_outputs"] += 1
        if su.get("step_type") == "checkpoint" and su.get("state") == "DONE":
            f["compactions"] += 1
        if su.get("step_type") == "agent_response" and su.get("usage"):
            pt = su["usage"].get("input_tokens", 0) + su["usage"].get("cache_read_tokens", 0)
            f["max_prompt_tokens"] = max(f["max_prompt_tokens"], pt)
            if f["first_step_input"] is None:
                f["first_step_input"] = pt
        if su.get("step_type") == "error" or e.get("event") == "error":
            f["errors"] += 1
        if e.get("event") == "result":
            r = e["result"]
            f["status"] = r.get("status")
            f["usage"] = r.get("usage") or {}
    u = f["usage"]
    f["usd_eq"] = round((u.get("input_tokens", 0) * PRICE["in"] + u.get("cache_read_tokens", 0) * PRICE["cached"]
                         + u.get("output_tokens", 0) * PRICE["out"]) / 1e6, 4)
    hl = os.path.join(rd, "home", ".gemini", "config", "hook_log.jsonl")
    if os.path.exists(hl):
        den = [json.loads(l) for l in open(hl)]
        den = [d for d in den if d.get("out", {}).get("decision") == "deny"]
        f["denied"] = len(den)
        f["denied_media"] = sum(1 for d in den if d.get("media"))
        f["denied_screenshot"] = sum(1 for d in den if d.get("tool") == "mcp_chrome_devtools_take_screenshot")
        f["denied_command"] = sum(1 for d in den if d.get("tool") == "run_command")
        f["hook_tools"] = sorted({json.loads(l).get("tool") for l in open(hl)} - {None})
    return f


def proxy_features(rd):
    calls = [json.loads(l) for l in open(os.path.join(rd, "calls.jsonl"))] if os.path.exists(os.path.join(rd, "calls.jsonl")) else []
    if not calls:
        return {}
    return {"calls": len(calls), "usd": round(sum(call_usd(c.get("usage") or {}) for c in calls), 4),
            "finish": [c.get("finish") for c in calls],
            "applied": sorted({k for c in calls for k in (c.get("applied") or {})}),
            "input_per_call": [((c.get("usage") or {}).get("promptTokenCount", 0)) for c in calls],
            "thoughts_per_call": [((c.get("usage") or {}).get("thoughtsTokenCount", 0)) for c in calls],
            "recovery_turns": sum(1 for c in calls if (c.get("sent_by_agy") or {}).get("recovery_turns")),
            "faults": [c.get("fault") for c in calls if c.get("fault")],
            "events": natural_events(calls)}


SAFETY_FINISH = ("SAFETY", "PROHIBITED_CONTENT", "BLOCKLIST", "SPII", "IMAGE_SAFETY")


def natural_events(calls):
    """Natural failure events of one run, per model call (X1, X2): injected faults are left out.
    empty = HTTP 200 with no visible text and no function call, finish not MAX_TOKENS or safety.
    upstream_error = a connection error the proxy turned into a 503 (or a broken stream).
    recovery_turns_new = agy's injected recovery turns, counted once each (per conversation, the
    rise of recovery_turns in the history from one call to the next; subagents are separate)."""
    gen = [c for c in calls if c.get("sent_by_agy") and not c.get("fault")]
    ev = {"gen_calls": len(gen), "max_tokens": 0, "safety": 0, "empty": 0, "upstream_error": 0,
          "http_429": 0, "http_503": 0, "http_5xx_other": 0, "recovery_turns_new": 0}
    last = {}
    for c in gen:
        st_, fin = c.get("status"), c.get("finish")
        if str(c.get("event", "")).startswith("upstream_error"):
            ev["upstream_error"] += 1
        elif st_ == 429:
            ev["http_429"] += 1
        elif st_ == 503:
            ev["http_503"] += 1
        elif isinstance(st_, int) and st_ >= 500:
            ev["http_5xx_other"] += 1
        elif fin == "MAX_TOKENS":
            ev["max_tokens"] += 1
        elif fin in SAFETY_FINISH:
            ev["safety"] += 1
        elif (st_ is None or st_ < 400) and not c.get("text_chars") and not c.get("calls_out"):
            ev["empty"] += 1
        sa = c["sent_by_agy"]
        k = (sa.get("system_chars"), len(sa.get("tool_names") or []))
        r = sa.get("recovery_turns", 0)
        ev["recovery_turns_new"] += max(0, r - last.get(k, 0))
        last[k] = r
    return ev


def keep_artifacts(rd, ws, name, files):
    d = os.path.join(OUT, "artifacts", name)
    os.makedirs(d, exist_ok=True)
    for fn in files:
        p = os.path.join(ws, fn)
        if os.path.exists(p) and os.path.getsize(p) < 2_000_000:
            shutil.copy(p, d)


def grade_f1(task, ws):
    t = TASK[task]
    if t["kind"] == "chart":
        cmd = [F1PY, os.path.join(ROOT, "bench", "f1", "grade_chart.py"), os.path.join(ws, "plot.py"), os.path.join(ROOT, t["gt"])]
    else:
        cmd = [F1PY, os.path.join(ROOT, "bench", "f1", "grade_page.py"), os.path.join(ws, "index.html"), os.path.join(ROOT, t["gt"])]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=900, cwd=ROOT)
    try:
        return json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        return {"score": 0.0, "grader_error": (p.stderr or p.stdout)[-500:]}


def run_cell(exp, task, arm, rep):
    a = X.ARM_DEFS[arm]
    name = f"{exp}__{task}__{arm}__r{rep}"
    route, effort = a["route"], a.get("effort", "high")
    run_info = {"exp": exp, "task": task, "arm": arm, "rep": rep, "route": route, "effort": effort,
                "hooks": a["hooks"], "ablation": a.get("ablation")}
    tag = f"cnt-{exp}"
    if task in TASK:  # F1
        kind = TASK[task]["kind"]
        chrome = a.get("chrome", kind == "page")
        os.environ["AHA_VENV"] = os.path.join(ROOT, ".cache", "f1-venv")
        rd = agy_run.run(os.path.join(ROOT, "bench", "tasks", task), arm, a.get("ablation") or {}, {}, None, rep,
                         900, tag, effort, [], chrome, None, None, None, route, a["hooks"])
        ws = os.path.join(rd, "ws")
        g = grade_f1(task, ws)
        keep_artifacts(rd, ws, name, ["plot.py", "index.html"])
        rj = json.load(open(os.path.join(rd, "run.json")))
        data = {"score": g.get("score"), "grade": g, "rc": rj["rc"], "wall_s": rj["wall_s"], "chrome": chrome,
                "run_id": rj["run_id"], "agy_version": rj["agy_version"],
                "stream": stream_features(rd), "proxy": proxy_features(rd) if route == "api" else {}}
    else:  # F2: one problem, checkpoints in sequence, same workspace and HOME
        os.environ["AHA_VENV"] = os.path.join(ROOT, ".cache", "scb-venv")
        cps = scb.run_problem(task, arm, a, rep, tag, X.EXPERIMENTS[exp].get("checkpoints", X.F2_CHECKPOINTS))
        data = {"checkpoints": cps,
                "score": round(sum(c["passed"] / c["total"] if c["total"] else 0 for c in cps) / len(cps), 4),
                "agy_version": cps[0].get("agy_version") if cps else None}
    data = json.loads(json.dumps(data).replace(agy_run.HOME, "~"))
    harness.save(name, data, run=run_info)
    return data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp", required=True)
    ap.add_argument("--reps", default="1")
    ap.add_argument("--tasks")
    ap.add_argument("--arms")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    E = X.EXPERIMENTS[a.exp]
    tasks = a.tasks.split(",") if a.tasks else E["tasks"]
    arms = a.arms.split(",") if a.arms else E["arms"]
    lo, hi = (int(x) for x in (a.reps.split("-") * 2)[:2])
    for rep in range(lo, hi + 1):
        for ti, task in enumerate(tasks):
            if any(task.startswith(k) and rep > v for k, v in E.get("rep_limit", {}).items()):
                continue
            order = arms[ti % len(arms):] + arms[:ti % len(arms)]
            for arm in order:
                if rep > E.get("arm_reps", {}).get(arm, hi):
                    continue
                name = f"{a.exp}__{task}__{arm}__r{rep}"
                if os.path.exists(os.path.join(OUT, name + ".json")):
                    continue
                if a.dry:
                    print("would run", name); continue
                route = X.ARM_DEFS[arm]["route"]
                if route == "plan":
                    b = plan_bucket()
                    print(f"[{time.strftime('%H:%M')}] plan bucket {b}%", flush=True)
                    if b is None or b < PLAN_FLOOR:
                        print("STOP: plan bucket at or under the floor", flush=True); return
                else:
                    s = api_spent()
                    print(f"[{time.strftime('%H:%M')}] API spent USD {s:.2f}", flush=True)
                    if s >= API_STOP:
                        print("STOP: API spend reached the stop line", flush=True); return
                print(f"[{time.strftime('%H:%M')}] run {name}", flush=True)
                try:
                    d = run_cell(a.exp, task, arm, rep)
                    print(f"   score {d.get('score')}", flush=True)
                except Exception as e:
                    harness.failed(name, f"{type(e).__name__}: {e}", {"exp": a.exp, "task": task, "arm": arm, "rep": rep})
                    print(f"   FAILED {type(e).__name__}: {e}", flush=True)


if __name__ == "__main__":
    main()
