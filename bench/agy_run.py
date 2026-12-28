"""Run agy headless once, on the API-key route through the rewriting proxy, in a sealed env.

    python bench/agy_run.py --task <dir with prompt.txt and repo/> --arm <name> [--ablation '{json}']
        [--settings '{json}'] [--hooks file] [--rep 1] [--timeout 1200] [--tag probe]

Isolation: a fresh HOME per run (no brain/, implicit/, conversations or settings from earlier
runs; nothing in ~/.gemini is read or written), SHELL=/bin/bash, empty ZDOTDIR, no real key
anywhere in the agent's env (only the proxy's placeholder key). Workspaces live in
~/.cache/aha-runs, outside ~/project and any git repo, so no ancestor AGENTS.md or rules apply.
"""
import argparse, json, os, shutil, subprocess, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.path.expanduser("~")
RUNS = os.environ.get("AHA_RUNS", os.path.join(HOME, ".cache", "aha-runs"))
AGY = os.path.join(HOME, ".local", "bin", "agy")
PROXY = os.environ.get("AHA_PROXY", "http://127.0.0.1:4100")
PROXY_KEY = os.environ.get("PROXY_LOCAL_KEY", "sk-local-agy")
ABLATION_FILE = os.path.join(ROOT, ".cache", "proxy", "ablation.json")
CALLS = os.path.join(ROOT, ".cache", "proxy", "calls.jsonl")
MODEL = "gemini-4-neon"
PLAN_TOKENS = ["antigravity-oauth-token-unified", "antigravity-oauth-token-unified-session", "installation_id"]


def git(ws, *a):
    subprocess.run(["git", "-c", "user.name=dev", "-c", "user.email=dev@example.com", *a], cwd=ws,
                   check=True, capture_output=True)


def run(task_dir, arm, ablation, settings, hooks, rep, timeout, tag, effort, extra_args, with_chrome=False, reuse_home=None, reuse_ws=None, prompt_file=None, route="api", hook_config=None):
    task = os.path.basename(os.path.normpath(task_dir))
    run_id = f"{tag}-{task}-{arm}-r{rep}-{int(time.time())}"
    rd = os.path.join(RUNS, run_id)
    ws, home, zd = (os.path.join(rd, x) for x in ("ws", "home", "zdotdir"))
    os.makedirs(zd)
    if reuse_home:
        # A later session of a multi-session task: same HOME (brain/, implicit/, memory) and same
        # workspace as the earlier run, new conversation.
        shutil.copytree(reuse_home, home, symlinks=True)
    else:
        os.makedirs(home)
    src = os.path.join(task_dir, "repo")
    if reuse_ws:
        ws = reuse_ws
    elif os.path.isdir(src):
        shutil.copytree(src, ws, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    else:
        os.makedirs(ws)
    if not reuse_ws:
        git(ws, "init", "-q"); git(ws, "add", "-A"); git(ws, "commit", "-qm", "init", "--allow-empty")
    cfg = os.path.join(home, ".gemini", "antigravity-cli")
    os.makedirs(cfg, exist_ok=True)
    if route == "plan":
        # Sign-in route: the plan quota, with a copy of agy's three sign-in files and nothing else
        # from ~/.gemini (no brain/, implicit/, conversations or settings). Never a proxy.
        for fn in PLAN_TOKENS:
            src_tok = os.path.join(HOME, ".gemini", "antigravity-cli", fn)
            if os.path.exists(src_tok) and not os.path.exists(os.path.join(cfg, fn)):
                shutil.copy2(src_tok, os.path.join(cfg, fn))
        st = dict(settings or {})
    else:
        st = {"modelProvider": "gemini", **(settings or {})}
    with open(os.path.join(cfg, "settings.json"), "w") as f:
        json.dump(st, f)
    if hook_config is not None:
        # Global hooks in the run's own HOME (the agent's workspace holds no hook files).
        hd = os.path.join(home, ".gemini", "config")
        os.makedirs(hd, exist_ok=True)
        if os.path.exists(os.path.join(hd, "hook_log.jsonl")):  # a carried HOME: keep the old log aside
            os.replace(os.path.join(hd, "hook_log.jsonl"), os.path.join(rd, "hook_log_previous.jsonl"))
        shutil.copy(os.path.join(ROOT, "bench", "hooks", "ablate_hook.py"), hd)
        hc = dict(hook_config)
        if hc.get("media_reads") == "deny_non_target" and "keep_sha256" not in hc:
            import hashlib
            hc["keep_sha256"] = sorted({hashlib.sha256(open(os.path.join(dp, fn), "rb").read()).hexdigest()
                                        for dp, _, fns in os.walk(src) for fn in fns}) if os.path.isdir(src) else []
        with open(os.path.join(hd, "hook_config.json"), "w") as f:
            json.dump(hc, f)
        hooks_json = {"ablate": {
            "PreToolUse": [{"matcher": "*", "hooks": [{"type": "command", "command": "python3 ./ablate_hook.py pre", "timeout": 10}]}],
            "PostToolUse": [{"matcher": "*", "hooks": [{"type": "command", "command": "python3 ./ablate_hook.py post", "timeout": 10}]}]}}
        with open(os.path.join(hd, "hooks.json"), "w") as f:
            json.dump(hooks_json, f)
    elif hooks:
        os.makedirs(os.path.join(home, ".gemini", "config"), exist_ok=True)
        shutil.copy(hooks, os.path.join(home, ".gemini", "config", "hooks.json"))
    with open(prompt_file or os.path.join(task_dir, "prompt.txt")) as f:
        prompt = f.read().strip()
    ab = {"run_id": run_id, **(ablation or {})}
    if ab.get("strip_media") == "keep_target" and "keep_sha256" not in ab:
        # The task's own input files (as given, before the agent touched anything) are the targets.
        import hashlib
        ab["keep_sha256"] = sorted({hashlib.sha256(open(os.path.join(dp, fn), "rb").read()).hexdigest()
                                    for dp, _, fns in os.walk(src) for fn in fns}) if os.path.isdir(src) else []
    if route == "api":
        with open(ABLATION_FILE, "w") as f:
            json.dump(ab, f)
    venv = os.environ.get("AHA_VENV")  # task venv first on PATH (the grader uses the same python)
    path = (f"{venv}/bin:" if venv else "") + f"{os.path.join(HOME, '.local', 'bin')}:/usr/local/bin:/usr/bin:/bin"
    env = {"HOME": home, "PATH": path,
           "LANG": "C.UTF-8", "TERM": "dumb", "NO_COLOR": "1", "USER": os.environ.get("USER", "dev"),
           "SHELL": "/bin/bash", "ZDOTDIR": zd}
    if route == "api":
        env.update({"GEMINI_API_KEY": PROXY_KEY, "GOOGLE_GEMINI_BASE_URL": PROXY})
    cmd = [AGY, "-p", prompt, "--output-format", "stream-json", "--dangerously-skip-permissions",
           "--print-timeout", f"{timeout}s", "--model", f"{MODEL}-{effort}", *extra_args]
    chrome = None
    if with_chrome:
        # agy's browser subagent attaches to a running Chrome through
        # $HOME/.config/google-chrome/DevToolsActivePort; start one headless Chrome per run there.
        # Chrome refuses remote debugging on what it thinks is its default profile, so Chrome gets
        # its own HOME while its profile sits where agy looks.
        udd = os.path.join(home, ".config", "google-chrome")
        os.makedirs(udd)
        os.makedirs(os.path.join(rd, "chrome-home"))
        chrome = subprocess.Popen(["google-chrome", "--headless=new", "--remote-debugging-port=0",
                                   f"--user-data-dir={udd}", "--no-first-run", "--no-default-browser-check",
                                   "--disable-gpu", "about:blank"], env={**env, "HOME": os.path.join(rd, "chrome-home")},
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(100):
            if os.path.exists(os.path.join(udd, "DevToolsActivePort")):
                break
            time.sleep(0.1)
    t0 = time.time()
    with open(os.path.join(rd, "stream.jsonl"), "w") as out, open(os.path.join(rd, "stderr.txt"), "w") as err:
        p = subprocess.run(cmd, cwd=ws, env=env, stdout=out, stderr=err, stdin=subprocess.DEVNULL,
                           timeout=timeout + 120)
    t1 = time.time()
    if chrome:
        chrome.terminate()
        try:
            chrome.wait(10)
        except subprocess.TimeoutExpired:
            chrome.kill()
    calls = []
    if route == "api" and os.path.exists(CALLS):
        with open(CALLS) as f:
            calls = [json.loads(l) for l in f if f'"{run_id}"' in l]
    res = {"run_id": run_id, "task": task, "arm": arm, "rep": rep, "rc": p.returncode,
           "wall_s": round(t1 - t0, 1), "chrome": with_chrome, "n_calls": len(calls), "ablation": ablation, "settings": st, "route": route, "hook_config": hook_config,
           "agy_version": subprocess.run([AGY, "--version"], capture_output=True, text=True).stdout.strip()}
    with open(os.path.join(rd, "calls.jsonl"), "w") as f:
        for c in calls:
            f.write(json.dumps(c) + "\n")
    with open(os.path.join(rd, "run.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps({k: res[k] for k in ("run_id", "rc", "wall_s", "n_calls")}))
    return rd


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", required=True)
    ap.add_argument("--arm", default="full")
    ap.add_argument("--ablation", default="{}")
    ap.add_argument("--settings", default="{}")
    ap.add_argument("--hooks")
    ap.add_argument("--rep", type=int, default=1)
    ap.add_argument("--timeout", type=int, default=1200)
    ap.add_argument("--tag", default="probe")
    ap.add_argument("--effort", default="high")
    ap.add_argument("--chrome", action="store_true")
    ap.add_argument("--reuse-home")
    ap.add_argument("--reuse-ws")
    ap.add_argument("--prompt-file")
    ap.add_argument("--route", default="api", choices=["api", "plan"])
    ap.add_argument("--hook-config")
    ap.add_argument("extra", nargs="*")
    a = ap.parse_args()
    run(a.task, a.arm, json.loads(a.ablation), json.loads(a.settings), a.hooks, a.rep, a.timeout, a.tag,
        a.effort, a.extra, a.chrome, a.reuse_home, a.reuse_ws, a.prompt_file, a.route,
        json.loads(a.hook_config) if a.hook_config else None)
