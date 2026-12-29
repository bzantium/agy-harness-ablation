"""Terminal-Bench 4.1.0 lane (F3): agy 1.6.4 in Harbor task containers, API route, behind the
rewriting proxy. One Harbor job per trial, serialized. bench/tb/README.md has the setup and the
integration notes.

    python bench/tb/run_tb.py status
    python bench/tb/run_tb.py oracle [--tasks a,b]                 # verifiers on the reference solutions, no model
    python bench/tb/run_tb.py run --tasks a,b --arms api_full,api_all_lean --reps 1-2 [--dry]
    python bench/tb/run_tb.py cleanup [--tasks a,b]                # remove the tasks' images, prune build cache

Adapted from gemini-harness-bench scripts/run_e5.py (E5): same tasks, Harbor 0.31.0, 30-minute agent
wall clock inside the container, a per-run USD cap that stops the agent (Harbor then verifies what
is there), task-by-task order with arms rotated per task and repeat, and a trial counts once the
verifier wrote a reward.

Per trial, on the host: the proxy's ablation file (.cache/proxy/ablation.json) gets the arm's rewrite
and the trial's run id (as bench/agy_run.py does), then Harbor runs bench/tb/agent.py:AgyTBAgent,
which points agy at the proxy on 127.0.0.1:4100 (host networking: bench/tb/netpatch.sh).

Results: results/raw/$RUN_TAG/X1__tb_<task>__<arm>__r<rep>.json (skipped if it exists), shaped like
the run_exp.py cells (score, wall_s, stream, proxy; plus pass, usd, calls and natural events). Agy's
stream and the proxy calls are copied to ~/.cache/aha-runs/<run_id>/ (run_id
cnt-X1-tb_<task>-<arm>-r<rep>-<ts>; smoke-... for tags that do not count), for analysis/why.py.
A trial with no reward (build failure, Harbor error) writes results/raw/$RUN_TAG/failed/<name>-<ts>.json
and no cell, so the next call reruns it.

Guards before every trial: the proxy answers on 127.0.0.1:4100; the netpatch is applied; no other
agy run is active on the host; free space on /mnt/c (the drive holding WSL's disks) and on Docker's
data root is at least --min-free-gb; API spend of all counted runs (proxy log, run ids starting with
cnt-, at list price, as API_STOP in bench/run_exp.py) is under --api-stop.
"""
import argparse, glob, json, os, re, shutil, socket, subprocess, sys, time

TB = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(TB))
sys.path.insert(0, os.path.join(ROOT, "bench"))
os.environ.setdefault("BENCH_PACKAGES", "")  # no framework versions to record
import harness  # noqa: E402

HOME = os.path.expanduser("~")
DATA = os.environ.get("TB_DATA", "/data/agy-harness-ablation")
HARBOR = os.path.join(os.environ.get("TB_HARBOR_VENV", os.path.join(DATA, "harbor-venv")), "bin", "harbor")
TASKS_DIR = os.environ.get("TB_TASKS", os.path.join(DATA, "tb4", "tasks"))
JOBS = os.path.join(DATA, "harbor-jobs")
RUNS = os.environ.get("AHA_RUNS", os.path.join(HOME, ".cache", "aha-runs"))
PROXY_DIR = os.path.join(ROOT, ".cache", "proxy")
ABLATION_FILE = os.path.join(PROXY_DIR, "ablation.json")
CALLS = os.path.join(PROXY_DIR, "calls.jsonl")
MAIN_PORT = 4100
PROXY_PORT = MAIN_PORT
WORKER = 0  # 0: the main proxy on :4100; k >= 1: worker k with its own proxy (configure_worker)
CLAIMS = os.path.join(ROOT, ".cache", "tb_claims")
DOCKER_CONFIG = os.path.join(ROOT, ".cache", "docker")
TAG = os.environ.get("RUN_TAG", "agy164-2026-12-29")
EXP = os.environ.get("TB_EXP", "X1")  # X2 for the recovery-stripped arm
TASKS = ["html-js-filter", "cargo-flight-dispatch", "wal-recovery-ordering", "session-window-debug",
         "interleaved-vigenere", "mvcc-lsm-compaction"]
PRICE = {"in": 3.00, "cached": 0.15, "out": 15.00}  # USD per 1M tokens, list price (bench/run_exp.py)
SAFETY = {"SAFETY", "PROHIBITED_CONTENT", "BLOCKLIST", "SPII", "RECITATION", "IMAGE_SAFETY"}


def arm_file(name):
    return json.load(open(os.path.join(ROOT, "bench", "arms", f"{name}.json")))


# Arm -> proxy ablation. api_full and api_all_lean are bench/experiments.py ARM_DEFS minus the
# COMMON hooks (no hooks on Terminal-Bench). api_plain is E3's cap8k_plain without the cap: agy's
# recovery turn is stripped, the output cap stays at agy's default.
ARMS = {
    "api_full": lambda: arm_file("full"),
    "api_all_lean": lambda: arm_file("all_lean"),
    "api_plain": lambda: {k: v for k, v in arm_file("cap8k_plain").items() if k != "max_output_tokens"},
}


def counted(tag):
    return not tag.startswith(("smoke", "dev", "probe"))


# ------------------------------------------------------------------------------------- guards
def call_usd(u):
    i, ca = u.get("promptTokenCount", 0), u.get("cachedContentTokenCount", 0)
    o = u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0)
    return ((i - ca) * PRICE["in"] + ca * PRICE["cached"] + o * PRICE["out"]) / 1e6


def proxy_logs():
    """Every proxy log: the main proxy's and each worker proxy's."""
    return [CALLS_MAIN] + sorted(glob.glob(os.path.join(PROXY_DIR, "w*", "calls.jsonl")))


CALLS_MAIN = CALLS


def api_spent(prefix="cnt-", exact=None):
    """USD at list price of proxied calls whose run id starts with prefix, over every proxy log
    (the spend guard), or of one run id in this process's own log (exact)."""
    tot = 0.0
    for path in ([CALLS] if exact else proxy_logs()):
        if not os.path.exists(path):
            continue
        for l in open(path):
            if exact and f'"{exact}"' not in l:
                continue
            try:
                c = json.loads(l)
            except ValueError:  # a line being written right now
                continue
            rid = c.get("run_id") or ""
            if (exact and rid == exact) or (not exact and rid.startswith(prefix)):
                tot += call_usd(c.get("usage") or {})
    return tot


def proxy_up(port=None):
    try:
        socket.create_connection(("127.0.0.1", port or PROXY_PORT), timeout=3).close()
        return True
    except OSError:
        return False


def configure_worker(k):
    """Worker k uses its own proxy on 4100+k with its own ablation file and log."""
    global WORKER, PROXY_PORT, ABLATION_FILE, CALLS
    WORKER, PROXY_PORT = k, MAIN_PORT + k
    d = os.path.join(PROXY_DIR, f"w{k}")
    os.makedirs(d, exist_ok=True)
    ABLATION_FILE, CALLS = os.path.join(d, "ablation.json"), os.path.join(d, "calls.jsonl")


def start_worker_proxy():
    """Start this worker's proxy through scripts/run_proxy.sh (which loads the key itself) unless one
    already answers on its port. Returns the process if this call started it."""
    if proxy_up():
        return None
    write_ablation({})
    # The key passes only to the proxy process (run_proxy.sh takes it from the env first, else the
    # shell rc); Harbor and the trial containers get denv(), which drops it.
    env = dict(os.environ)
    env.update({"PROXY_PORT": str(PROXY_PORT), "ABLATION_FILE": ABLATION_FILE, "PROXY_LOG": CALLS})
    p = subprocess.Popen(["bash", os.path.join(ROOT, "scripts", "run_proxy.sh")], env=env, cwd=ROOT,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
    for _ in range(60):
        if proxy_up():
            return p
        if p.poll() is not None:
            break
        time.sleep(0.5)
    p.kill()
    sys.exit(f"STOP: worker {WORKER} proxy did not come up on :{PROXY_PORT}")


def mem_available_mb():
    for l in open("/proc/meminfo"):
        if l.startswith("MemAvailable:"):
            return int(l.split()[1]) // 1024
    return 0


def netpatched():
    return subprocess.run(["bash", os.path.join(TB, "netpatch.sh"), "status"], capture_output=True,
                          text=True).stdout.strip() == "patched"


def other_agy():
    """Host-side agy runs on the main proxy (bench/agy_run.py runs ~/.local/bin/agy with
    GOOGLE_GEMINI_BASE_URL=http://127.0.0.1:4100: a run_exp.py API cell). Plan-route runs do not use
    a proxy and are allowed; TB workers' agy runs in containers (/opt/aha/bin/agy), not matched."""
    out = subprocess.run(["pgrep", "-f", r"\.local/bin/agy -p"], capture_output=True, text=True).stdout
    api = []
    for pid in out.split():
        try:
            env = open(f"/proc/{pid}/environ", "rb").read().split(b"\0")
        except OSError:
            continue
        if any(e.startswith(b"GOOGLE_GEMINI_BASE_URL=") and e.rstrip(b"/").endswith(b":%d" % MAIN_PORT) for e in env):
            api.append(pid)
    return api


def docker_root():
    try:
        return subprocess.run(["docker", "info", "-f", "{{.DockerRootDir}}"], env=denv(), capture_output=True,
                              text=True, timeout=30).stdout.strip() or "/"
    except Exception:
        return "/"


def free_gb(path):
    while not os.path.exists(path):
        path = os.path.dirname(path)
    return shutil.disk_usage(path).free / 1e9


def denv(**extra):
    env = {k: v for k, v in os.environ.items() if k not in ("GEMINI_API_KEY", "GOOGLE_API_KEY")}
    env.update({"DOCKER_CONFIG": DOCKER_CONFIG, "PYTHONPATH": ROOT, **extra})
    return env


def check_disk(min_gb):
    for p in ("/mnt/c", docker_root(), DATA):
        f = free_gb(p)
        if f < min_gb:
            sys.exit(f"STOP: {p} has {f:.1f} GB free, under {min_gb}")


def check_common(a):
    if not os.path.isdir(TASKS_DIR):
        sys.exit(f"no tasks at {TASKS_DIR}: run bash bench/tb/setup.sh")
    if not netpatched():
        sys.exit("STOP: host networking patch not applied (bash bench/tb/netpatch.sh apply)")
    check_disk(a.min_free_gb)


# -------------------------------------------------------------------------------- features
def stream_features(path):
    """What the agent did, from agy's stream-json (the generic part of run_exp.stream_features)."""
    f = {"steps": 0, "tools": {}, "subagent_calls": 0, "status": None, "usage": {}, "first_step_input": None,
         "errors": 0, "error_texts": []}
    try:
        lines = [json.loads(l) for l in open(path) if l.startswith("{")]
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
        if su.get("step_type") == "agent_response" and su.get("usage") and f["first_step_input"] is None:
            f["first_step_input"] = su["usage"].get("input_tokens", 0) + su["usage"].get("cache_read_tokens", 0)
        if su.get("step_type") == "error" or e.get("event") == "error":
            f["errors"] += 1
            f["error_texts"].append(str(su.get("error") or e.get("error") or e.get("message") or "")[:200])
        if e.get("event") == "result":
            r = e.get("result") or {}
            f["status"] = r.get("status")
            f["usage"] = r.get("usage") or {}
    u = f["usage"]
    f["usd_eq"] = round((u.get("input_tokens", 0) * PRICE["in"] + u.get("cache_read_tokens", 0) * PRICE["cached"]
                         + u.get("output_tokens", 0) * PRICE["out"]) / 1e6, 4)
    return f


def proxy_features(calls):
    """As run_exp.proxy_features, plus natural loop events per type (archive/research-post/plan.md X2)."""
    if not calls:
        return {}
    gen = [c for c in calls if "call_index" in c]
    ev = {"cutoff": 0, "safety": 0, "empty": 0, "http_error": 0, "other_finish": 0, "rewrite_err": 0}
    detail = []
    prev_rt = 0
    for c in gen:
        fin, st = c.get("finish"), c.get("status", 200)
        kind = None
        if c.get("rewrite_err"):
            ev["rewrite_err"] += 1
        if st and st >= 400:
            kind = "http_error"
        elif fin == "MAX_TOKENS":
            kind = "cutoff"
        elif fin in SAFETY:
            kind = "safety"
        elif fin in ("STOP", None) and not c.get("calls_out") and not c.get("text_chars"):
            kind = "empty"
        elif fin not in ("STOP", None):
            kind = "other_finish"
        if kind:
            ev[kind] += 1
            detail.append({"i": c.get("call_index"), "kind": kind, "finish": fin, "status": st,
                           **({"error": c["error"][:200]} if c.get("error") else {})})
        rt = (c.get("sent_by_agy") or {}).get("recovery_turns", 0) or 0
        if rt > prev_rt:
            detail.append({"i": c.get("call_index"), "kind": "recovery_turn_sent", "n": rt - prev_rt})
        prev_rt = max(prev_rt, rt)
    # "empty" on the last call is agy's normal end of turn only if it carried text; a final STOP with
    # no text and no call is still counted, and listed in detail for a hand check.
    ev["recovery_turns_sent"] = prev_rt
    ev["plain_resend_stripped"] = sum(int(a.split(":")[1]) for c in gen for a in (c.get("applied") or [])
                                      if a.startswith("plain_resend:"))
    return {"calls": len(gen), "usd": round(sum(call_usd(c.get("usage") or {}) for c in gen), 4),
            "finish": [c.get("finish") for c in gen],
            "status": [c.get("status") for c in gen],
            "applied": sorted({k.split(":")[0] for c in gen for k in (c.get("applied") or [])}),
            "input_per_call": [((c.get("usage") or {}).get("promptTokenCount", 0)) for c in gen],
            "thoughts_per_call": [((c.get("usage") or {}).get("thoughtsTokenCount", 0)) for c in gen],
            "output_per_call": [((c.get("usage") or {}).get("candidatesTokenCount", 0)) for c in gen],
            "recovery_turns": sum(1 for c in gen if (c.get("sent_by_agy") or {}).get("recovery_turns")),
            "faults": [c.get("fault") for c in gen if c.get("fault")],
            "events": ev, "event_detail": detail}


# ---------------------------------------------------------------------------------- harbor
def harbor(task, job_dir, job, agent_args, log, agent_timeout, on_poll=None):
    """One Harbor job (one trial). Returns the trial folder."""
    mult = (agent_timeout + 120) / 28800  # every TB4 task's agent timeout is 28,800 s
    shutil.rmtree(os.path.join(job_dir, job), ignore_errors=True)  # a half-finished earlier attempt
    os.makedirs(job_dir, exist_ok=True)
    os.makedirs(os.path.dirname(log), exist_ok=True)
    cmd = [HARBOR, "run", "-p", TASKS_DIR, "-i", task, *agent_args, "-n", "1", "-o", job_dir, "--job-name", job,
           "--agent-timeout-multiplier", f"{mult:.5f}", "-y"]
    with open(log, "w") as lf:
        p = subprocess.Popen(cmd, env=denv(AHA_AGENT_TIMEOUT=str(agent_timeout),
                                           AHA_CONTAINER_PROXY=f"http://127.0.0.1:{PROXY_PORT}"),
                             cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT)
        while p.poll() is None:
            time.sleep(15)
            if on_poll:
                trials = [d for d in glob.glob(os.path.join(job_dir, job, f"{task}__*")) if os.path.isdir(d)]
                on_poll(os.path.basename(trials[0]) if trials else None)
    trials = [d for d in glob.glob(os.path.join(job_dir, job, f"{task}__*")) if os.path.isdir(d)]
    return trials[0] if trials else None


def trial_result(trial):
    r = {}
    if trial and os.path.exists(os.path.join(trial, "result.json")):
        r = json.load(open(os.path.join(trial, "result.json")))
    rew = (r.get("verifier_result") or {}).get("rewards")
    return r, (rew or {}).get("reward") if rew else None


def trial_containers(trial_name):
    """Running containers of one trial. Harbor's compose project is the trial name (task__<random>),
    lowercased; its services are <trial>-main-1 (agent) and <trial>__verifier__... (verifier)."""
    names = subprocess.run(["docker", "ps", "--format", "{{.Names}}"], env=denv(), capture_output=True,
                           text=True).stdout.split()
    return [n for n in names if trial_name and n.lower().startswith(trial_name.lower())]


def stop_agent(trial_name):
    for n in trial_containers(trial_name):
        subprocess.run(["docker", "exec", n, "pkill", "-9", "-f", "/opt/aha/bin/agy"], env=denv(),
                       capture_output=True)


def _mb(x):
    m = re.match(r"([\d.]+)\s*([KMGT]?i?B)", x.strip())
    if not m:
        return 0.0
    return float(m.group(1)) * {"B": 1 / 2**20, "KiB": 1 / 1024, "kB": 1 / 1024, "MiB": 1, "MB": 1, "GiB": 1024,
                                "GB": 1024, "TiB": 2**20}.get(m.group(2), 1)


def trial_mem_mb(trial_name):
    """Memory in use now by the trial's containers (docker stats), MB, summed."""
    cs = trial_containers(trial_name)
    if not cs:
        return 0.0
    out = subprocess.run(["docker", "stats", "--no-stream", "--format", "{{.MemUsage}}", *cs], env=denv(),
                         capture_output=True, text=True, timeout=60).stdout
    return round(sum(_mb(l.split("/")[0]) for l in out.splitlines() if l.strip()), 1)


def write_ablation(ab):
    os.makedirs(os.path.dirname(ABLATION_FILE), exist_ok=True)
    tmp = ABLATION_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(ab, f)
    os.replace(tmp, ABLATION_FILE)


def run_trial(task, arm, rep, a, out):
    name = f"{EXP}__tb_{task}__{arm}__r{rep}"
    prefix = "cnt" if counted(a.tag) else "smoke"
    run_id = f"{prefix}-{EXP}-tb_{task}-{arm}-r{rep}-{int(time.time())}"
    ab = {"run_id": run_id, **ARMS[arm]()}
    job_dir = os.path.join(JOBS, a.tag)
    log = os.path.join(DATA, "logs", f"{run_id}.log")
    os.makedirs(os.path.dirname(log), exist_ok=True)
    write_ablation(ab)
    state = {"capped": False, "usd": 0.0, "mem_peak_mb": 0.0}

    def poll(trial_name):
        state["usd"] = api_spent(exact=run_id)
        try:
            state["mem_peak_mb"] = max(state["mem_peak_mb"], trial_mem_mb(trial_name))
        except Exception:
            pass
        if state["usd"] > a.run_cap and not state["capped"]:
            stop_agent(trial_name)
            state["capped"] = True
            print(f"   run cap: USD {state['usd']:.2f} > {a.run_cap}; agent stopped, Harbor verifies what is there",
                  flush=True)

    t0 = time.time()
    try:
        trial = harbor(task, job_dir, run_id, ["-a", "bench.tb.agent:AgyTBAgent", "--ak", f"run_id={run_id}",
                                              "--ak", f"effort={a.effort}"], log, a.agent_timeout, poll)
    finally:
        write_ablation({})  # stray calls between trials stay unattributed
    t1 = time.time()
    r, reward = trial_result(trial)
    calls = []
    if os.path.exists(CALLS):
        calls = [json.loads(l) for l in open(CALLS) if f'"{run_id}"' in l]
        calls = [c for c in calls if c.get("run_id") == run_id]
    # Run folder for analysis/why.py --extract: agy's stream, stderr, the proxy calls and run.json.
    rd = os.path.join(RUNS, run_id)
    os.makedirs(rd, exist_ok=True)
    ag = os.path.join(trial, "agent") if trial else None
    for fn in ("stream.jsonl", "stderr.txt", "rc", "t0", "t1", "aha_meta.json"):
        if ag and os.path.exists(os.path.join(ag, fn)):
            shutil.copy(os.path.join(ag, fn), rd)
    if trial:
        for fn in ("result.json", "trial.log"):
            if os.path.exists(os.path.join(trial, fn)):
                shutil.copy(os.path.join(trial, fn), os.path.join(rd, f"harbor_{fn}"))
        if os.path.isdir(os.path.join(trial, "verifier")):
            shutil.copytree(os.path.join(trial, "verifier"), os.path.join(rd, "verifier"), dirs_exist_ok=True)
    with open(os.path.join(rd, "calls.jsonl"), "w") as f:
        for c in calls:
            f.write(json.dumps(c) + "\n")

    def rd_file(fn):
        try:
            return open(os.path.join(rd, fn)).read().strip()
        except OSError:
            return None
    try:
        wall = round(float(rd_file("t1")) - float(rd_file("t0")), 1)
    except (TypeError, ValueError):
        wall = None
    rc = rd_file("rc")
    sf, pf = stream_features(os.path.join(rd, "stream.jsonl")), proxy_features(calls)
    run_info = {"exp": EXP, "task": f"tb_{task}", "arm": arm, "rep": rep, "route": "api", "effort": a.effort,
                "hooks": None, "ablation": ARMS[arm](), "settings": {"modelProvider": "gemini"},
                "bench": "terminal-bench-4.1.0", "harbor": "0.31.0", "agent_timeout_s": a.agent_timeout,
                "run_cap_usd": a.run_cap, "counted": counted(a.tag), "worker": WORKER, "proxy_port": PROXY_PORT}
    hb = {"job": os.path.relpath(os.path.join(job_dir, run_id), DATA), "trial": os.path.basename(trial) if trial else None,
          "task_checksum": r.get("task_checksum"), "exception": (r.get("exception_info") or {}).get("exception_type")
          if r.get("exception_info") else None,
          **{k: r.get(k) for k in ("environment_setup", "agent_setup", "agent_execution", "verifier")}}
    data = {"exp": EXP, "task": f"tb_{task}", "arm": arm, "rep": rep, "pass": reward, "score": reward,
            "usd": pf.get("usd", 0.0), "calls": pf.get("calls", 0), "wall_s": wall, "harbor_wall_s": round(t1 - t0, 1),
            "rc": int(rc) if rc and rc.lstrip("-").isdigit() else rc, "run_cap_hit": state["capped"],
            "mem_peak_mb": state["mem_peak_mb"], "worker": WORKER,
            "run_id": run_id, "agy_version": "1.6.4", "events": pf.get("events", {}),
            "stream": sf, "proxy": pf, "harbor": hb}
    with open(os.path.join(rd, "run.json"), "w") as f:
        json.dump({k: data[k] for k in ("run_id", "task", "arm", "rep", "pass", "usd", "calls", "wall_s", "rc")}
                  | {"ablation": ab, "route": "api"}, f, indent=1)
    data = json.loads(json.dumps(data).replace(HOME, "~"))
    harness.OUT = out
    if reward is None:
        harness.OUT = os.path.join(out, "failed")
        harness.save(f"{name}-{int(t0)}", {"failed": True, "error": hb.get("exception") or "no verifier reward", **data},
                     run=run_info)
        harness.OUT = out
    else:
        harness.save(name, data, run=run_info)
    return data


# ---------------------------------------------------------------------------------- commands
def cmd_status(a):
    if a.worker:
        configure_worker(a.worker)
    print(json.dumps({"tag": a.tag, "counted": counted(a.tag), "worker": WORKER, "proxy_port": PROXY_PORT,
                      "proxy_up": proxy_up(), "netpatch": netpatched(), "mem_available_mb": mem_available_mb(),
                      "api_spent_counted_usd": round(api_spent(), 2), "api_stop_usd": a.api_stop,
                      "free_gb": {p: round(free_gb(p), 1) for p in ("/mnt/c", docker_root(), DATA)},
                      "other_agy": other_agy(), "ablation": json.load(open(ABLATION_FILE)) if os.path.exists(ABLATION_FILE) else None},
                     indent=1))


def cmd_oracle(a):
    check_common(a)
    out = os.path.join(ROOT, "results", "raw", a.tag)
    for task in a.tasks.split(","):
        job = f"oracle-{task}"
        t0 = time.time()
        trial = harbor(task, os.path.join(JOBS, a.tag), job, ["-a", "oracle"],
                       os.path.join(DATA, "logs", f"{a.tag}-{job}.log"), 1800)
        r, reward = trial_result(trial)
        exc = (r.get("exception_info") or {}).get("exception_type") if r.get("exception_info") else None
        harness.OUT = out
        harness.save(f"oracle__tb_{task}", {"task": f"tb_{task}", "agent": "oracle", "reward": reward, "exception": exc,
                                            "task_checksum": r.get("task_checksum"), "harbor_wall_s": round(time.time() - t0, 1),
                                            **{k: r.get(k) for k in ("environment_setup", "agent_execution", "verifier")}},
                     run={"bench": "terminal-bench-4.1.0", "harbor": "0.31.0", "agent": "oracle"})
        print(f"[{time.strftime('%H:%M:%S')}] oracle {task}: reward {reward} exception {exc} "
              f"({time.time() - t0:.0f}s); /mnt/c free {free_gb('/mnt/c'):.1f} GB", flush=True)


def plan(a):
    """(rep, task, arm) in run order: per repeat, task by task, arms rotated by (task index + rep).
    --arm-reps "api_full:1-3,api_all_lean:1" gives each arm its own repeats; else --arms x --reps."""
    if a.arm_reps:
        spec = {}
        for part in a.arm_reps.split(","):
            arm, r = part.split(":")
            lo, hi = (int(x) for x in (r.split("-") * 2)[:2])
            spec[arm] = range(lo, hi + 1)
    else:
        lo, hi = (int(x) for x in (a.reps.split("-") * 2)[:2])
        spec = {arm: range(lo, hi + 1) for arm in a.arms.split(",")}
    for arm in spec:
        if arm not in ARMS:
            sys.exit(f"unknown arm {arm}; one of {sorted(ARMS)}")
    arms = list(spec)
    tasks = a.tasks.split(",")
    for rep in range(min(min(r) for r in spec.values()), max(max(r) for r in spec.values()) + 1):
        for task in tasks:
            ti = TASKS.index(task) if task in TASKS else tasks.index(task)
            k = (ti + rep) % len(arms)
            for arm in arms[k:] + arms[:k]:
                if rep in spec[arm]:
                    yield rep, task, arm


def cell_path(out, task, arm, rep):
    return os.path.join(out, f"{EXP}__tb_{task}__{arm}__r{rep}.json")


def guard(a, out):
    """Checks before every trial; returns a reason to stop, or None."""
    if not proxy_up():
        return (f"proxy not answering on 127.0.0.1:{PROXY_PORT}" +
                (" (bash scripts/run_proxy.sh &)" if not WORKER else ""))
    if other_agy():
        return "a run_exp.py API cell (host agy on :4100) is active; the main proxy has one ablation at a time"
    for p in ("/mnt/c", docker_root(), DATA):
        f = free_gb(p)
        if f < a.min_free_gb:
            return f"{p} has {f:.1f} GB free, under {a.min_free_gb}"
    s = api_spent()
    print(f"[{time.strftime('%H:%M:%S')}] w{WORKER} API spent (counted, all proxies) USD {s:.2f}; "
          f"MemAvailable {mem_available_mb()} MB", flush=True)
    if s >= a.api_stop:
        return f"API spend {s:.2f} reached the stop line {a.api_stop}"
    return None


def one(a, out, rep, task, arm):
    name = f"{EXP}__tb_{task}__{arm}__r{rep}"
    print(f"[{time.strftime('%H:%M:%S')}] w{WORKER} run {name} (tag {a.tag})", flush=True)
    d = run_trial(task, arm, rep, a, out)
    ev = {k: v for k, v in (d.get("events") or {}).items() if v}
    print(f"   w{WORKER} {name}: pass {d['pass']} usd {d['usd']:.3f} calls {d['calls']} wall {d['wall_s']}s "
          f"mem_peak {d.get('mem_peak_mb')} MB events {ev or '-'}"
          f"{' FAILED (no reward, will rerun): ' + str(d['harbor'].get('exception')) if d['pass'] is None else ''}",
          flush=True)


def _pid_alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except (OSError, ValueError):
        return False


def claim(tag, task):
    """Atomic claim of a whole task for this worker (mkdir); a claim whose pid is dead is taken over."""
    d = os.path.join(CLAIMS, tag, task)
    os.makedirs(os.path.dirname(d), exist_ok=True)
    try:
        os.mkdir(d)
    except FileExistsError:
        try:
            pid = int(open(os.path.join(d, "pid")).read())
        except (OSError, ValueError):
            pid = None
        if pid is None or _pid_alive(pid):
            return False
        shutil.rmtree(d, ignore_errors=True)
        try:
            os.mkdir(d)
        except FileExistsError:
            return False
    with open(os.path.join(d, "pid"), "w") as f:
        f.write(f"{os.getpid()}")
    with open(os.path.join(d, "worker"), "w") as f:
        f.write(str(WORKER))
    return True


def release(tag, task):
    shutil.rmtree(os.path.join(CLAIMS, tag, task), ignore_errors=True)


def cmd_run(a):
    out = os.path.join(ROOT, "results", "raw", a.tag)
    todo = [c for c in plan(a) if not os.path.exists(cell_path(out, c[1], c[2], c[0]))]
    if a.dry:
        for rep, task, arm in todo:
            print("would run", f"{EXP}__tb_{task}__{arm}__r{rep}")
        return
    if a.worker:
        configure_worker(a.worker)
    check_common(a)
    proxy = start_worker_proxy() if a.worker else None
    try:
        if a.queue:
            run_queue(a, out)
        else:
            for rep, task, arm in todo:
                if os.path.exists(cell_path(out, task, arm, rep)):
                    continue
                why = guard(a, out)
                if why:
                    sys.exit(f"STOP: {why}")
                one(a, out, rep, task, arm)
    finally:
        if proxy:
            proxy.terminate()
            try:
                proxy.wait(10)
            except subprocess.TimeoutExpired:
                proxy.kill()
            print(f"w{WORKER} proxy on :{PROXY_PORT} stopped", flush=True)


def run_queue(a, out):
    """Worker loop: claim a task with trials left, run its trials in plan order, release, repeat.
    Workers numbered above --keep-workers stop (releasing their task) when MemAvailable drops under
    --mem-floor-mb; every worker waits while it is under --mem-wait-mb before starting a trial."""
    while True:
        left = {}
        for rep, task, arm in plan(a):
            if not os.path.exists(cell_path(out, task, arm, rep)):
                left.setdefault(task, []).append((rep, task, arm))
        if not left:
            print(f"[{time.strftime('%H:%M:%S')}] w{WORKER}: no trials left", flush=True)
            return
        task = next((t for t in left if claim(a.tag, t)), None)
        if task is None:
            time.sleep(60)  # all remaining tasks are claimed by live workers; a released one may come back
            continue
        print(f"[{time.strftime('%H:%M:%S')}] w{WORKER} claimed {task}: {len(left[task])} trials", flush=True)
        try:
            for rep, t, arm in left[task]:
                if os.path.exists(cell_path(out, t, arm, rep)):
                    continue
                while mem_available_mb() < a.mem_wait_mb:
                    if a.worker > a.keep_workers and mem_available_mb() < a.mem_floor_mb:
                        print(f"[{time.strftime('%H:%M:%S')}] w{WORKER}: MemAvailable {mem_available_mb()} MB under "
                              f"{a.mem_floor_mb}; this worker stops, {task} goes back to the queue", flush=True)
                        return
                    print(f"[{time.strftime('%H:%M:%S')}] w{WORKER}: MemAvailable {mem_available_mb()} MB; waiting",
                          flush=True)
                    time.sleep(30)
                why = guard(a, out)
                if why:
                    sys.exit(f"STOP: w{WORKER}: {why}")
                one(a, out, rep, t, arm)
        finally:
            release(a.tag, task)


def cmd_cleanup(a):
    """Remove the tasks' Harbor containers and images and prune the build cache (run_e5.cleanup)."""
    d = lambda *c: subprocess.run(["docker", *c], env=denv(), capture_output=True, text=True).stdout.split()
    for task in a.tasks.split(","):
        ctrs = [n for n in d("ps", "-a", "--format", "{{.Names}}") if n.startswith(f"{task}__")]
        if ctrs:
            d("rm", "-f", *ctrs)
        imgs = [i for i in d("images", "--format", "{{.Repository}}:{{.Tag}}")
                if i.startswith(f"{task}__") or i.startswith("hb__")]
        if imgs:
            d("rmi", "-f", *imgs)
        print(f"cleanup {task}: {len(ctrs)} containers, {len(imgs)} images", flush=True)
    d("builder", "prune", "-f")
    print(f"build cache pruned; /mnt/c free {free_gb('/mnt/c'):.1f} GB")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cmd", choices=["status", "oracle", "run", "cleanup"])
    ap.add_argument("--tasks", default=",".join(TASKS))
    ap.add_argument("--arms", default="api_full,api_all_lean")
    ap.add_argument("--reps", default="1", help="one repeat (2) or a range (1-2)")
    ap.add_argument("--tag", default=TAG, help="results/raw/<tag>; tags starting smoke/dev/probe do not count")
    ap.add_argument("--effort", default="high")
    ap.add_argument("--agent-timeout", type=int, default=1800)
    ap.add_argument("--run-cap", type=float, default=6.0, help="USD per trial before the agent is stopped (E5: 6)")
    ap.add_argument("--api-stop", type=float, default=float(os.environ.get("TB_API_STOP", "350")))
    ap.add_argument("--min-free-gb", type=float, default=20.0)
    ap.add_argument("--arm-reps", help='per-arm repeats, e.g. "api_full:1-3,api_all_lean:1" (overrides --arms/--reps)')
    ap.add_argument("--worker", type=int, default=0, help="k >= 1: own proxy on 4100+k (.cache/proxy/w<k>/)")
    ap.add_argument("--queue", action="store_true", help="claim whole tasks from a queue shared by the workers")
    ap.add_argument("--keep-workers", type=int, default=2, help="workers above this number stop on low memory")
    ap.add_argument("--mem-floor-mb", type=int, default=2048)
    ap.add_argument("--mem-wait-mb", type=int, default=3072)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    {"status": cmd_status, "oracle": cmd_oracle, "run": cmd_run, "cleanup": cmd_cleanup}[a.cmd](a)


if __name__ == "__main__":
    main()
