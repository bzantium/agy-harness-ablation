"""SlopCodeBench (scb-problems) driver for agy: one session per checkpoint, same workspace.

    python bench/scb.py --problem file_backup --arm full [--checkpoints 1-2] [--ablation '{}']
        [--state carry|fresh_home] [--rep 1] [--tag probe]
    python bench/scb.py --problem file_backup --reference [--checkpoints 1-4]   # grader check, no agy

Each checkpoint's spec (checkpoint_N.md, placeholders filled for a Python entry file) is a new agy
conversation in the same workspace. `--state carry` keeps agy's HOME (brain/, implicit/) between
checkpoints, as a user would get; `fresh_home` gives every checkpoint a new HOME. After each
checkpoint the problem's own pytest suite runs against the workspace (that checkpoint's tests;
the suite is never visible to the agent).
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agy_run  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCB = os.path.join(ROOT, ".cache", "scb-problems")
PY = os.path.join(ROOT, ".cache", "scb-venv", "bin", "python")


def spec(problem, cp, entry):
    with open(os.path.join(SCB, problem, f"checkpoint_{cp}.md")) as f:
        t = f.read()
    t = re.sub(r"<!--.*?-->\s*", "", t, count=1, flags=re.S)  # canary header
    t = t.replace("%%%ENTRYPOINT:entry_file%%%", f"{entry}.py").replace("%%%ENTRYPOINT:entry_command%%%", f"python {entry}.py")
    return t


def grade(problem, cp, ws, entry, out_dir):
    with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, ".cache")) as td:
        tests = os.path.join(td, "tests")
        shutil.copytree(os.path.join(SCB, problem, "tests"), tests)
        files = os.path.join(SCB, problem, "files")
        if os.path.isdir(files):
            shutil.copytree(files, os.path.join(tests, "assets", "files"))
        junit = os.path.join(out_dir, f"junit_cp{cp}.xml")
        p = subprocess.run([PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-o", "addopts=", f"--rootdir={td}",
                            f"--basetemp={os.path.join(td, 'bt')}", f"--junitxml={junit}",
                            os.path.join(tests, f"test_checkpoint_{cp}.py"),
                            f"--entrypoint={PY} {os.path.join(ws, entry + '.py')}", f"--checkpoint=checkpoint_{cp}"],
                           cwd=td, capture_output=True, text=True, timeout=1800)
    tail = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else p.stderr[-300:]
    m = {k: int(v) for v, k in re.findall(r"(\d+) (passed|failed|error|errors)", tail)}
    passed, failed = m.get("passed", 0), m.get("failed", 0) + m.get("error", 0) + m.get("errors", 0)
    return {"cp": cp, "passed": passed, "failed": failed, "total": passed + failed, "summary": tail}


def regrade(run_dirs, problem, entry):
    """Grade finished checkpoint runs again (e.g. after a grader fix); the agent is not rerun."""
    out = []
    for rd in run_dirs:
        cp = int(re.search(r"-cp(\d+)-", os.path.basename(rd)).group(1))
        ws = json.load(open(os.path.join(rd, "run.json"))).get("ws") or os.path.join(rd, "ws")
        g = grade(problem, cp, ws, entry, rd)
        json.dump(g, open(os.path.join(rd, "grade.json"), "w"))
        out.append(g)
    return out


def grade_reference(problem, cps, out_dir):
    """The grader on the problem's own reference solution (zero model cost): solutions/checkpoint_N is
    copied to a scratch workspace and graded as an agent's workspace would be."""
    import yaml
    entry = yaml.safe_load(open(os.path.join(SCB, problem, "config.yaml")))["entry_file"]
    out = []
    for cp in cps:
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, ".cache")) as td:
            ws = os.path.join(td, "ws")
            shutil.copytree(os.path.join(SCB, problem, "solutions", f"checkpoint_{cp}"), ws)
            files = os.path.join(SCB, problem, "files")
            if os.path.isdir(files) and not os.path.exists(os.path.join(ws, "files")):
                shutil.copytree(files, os.path.join(ws, "files"))  # as the agent's workspace has them
            d = os.path.join(out_dir, problem)
            os.makedirs(d, exist_ok=True)
            out.append({"problem": problem, **grade(problem, cp, ws, entry, d)})
    return out


# Every package in scripts/setup_data.sh's pinned scb-venv list (pytest aside).
ENV_NOTE = ("Environment: Python 3.12 is available as `python`, with these packages installed: pyyaml, "
            "toml, jsonschema, deepdiff, httpx, requests, pyarrow, pandas, numpy, matplotlib, lxml, cssselect, "
            "beautifulsoup4. Installing packages is not possible.\n\n")


def archive_ws(ws, out_dir, name):
    """The workspace as graded (source files under 1 MB, no .git), for regrading from the repo."""
    import tarfile
    os.makedirs(out_dir, exist_ok=True)
    with tarfile.open(os.path.join(out_dir, name + ".tar.gz"), "w:gz") as tf:
        for dp, dns, fns in os.walk(ws):
            dns[:] = [d for d in dns if d not in (".git", "__pycache__", ".venv", "node_modules")]
            for fn in fns:
                fp = os.path.join(dp, fn)
                if os.path.getsize(fp) < 1_000_000:
                    tf.add(fp, arcname=os.path.relpath(fp, ws))


def run_problem(problem, arm, a, rep, tag, cp_range):
    """Counted runs (bench/run_exp.py): checkpoints cp_range[0]..cp_range[1] of one problem, one agy
    session each, same workspace and HOME (`carry`), graded after each checkpoint."""
    import yaml
    cfg = yaml.safe_load(open(os.path.join(SCB, problem, "config.yaml")))
    entry = cfg["entry_file"]
    task_dir = os.path.join(ROOT, ".cache", "scb-tasks", problem)
    os.makedirs(os.path.join(task_dir, "repo"), exist_ok=True)
    files = os.path.join(SCB, problem, "files")
    if os.path.isdir(files) and not os.path.exists(os.path.join(task_dir, "repo", "files")):
        shutil.copytree(files, os.path.join(task_dir, "repo", "files"))
    out, home, ws = [], None, None
    for cp in range(cp_range[0], cp_range[1] + 1):
        pf = os.path.join(task_dir, f"prompt_cp{cp}.txt")
        with open(pf, "w") as f:
            f.write(ENV_NOTE + spec(problem, cp, entry))
        rd = agy_run.run(task_dir, f"{arm}-cp{cp}", a.get("ablation") or {}, {}, None, rep, 1800, tag,
                         a.get("effort", "high"), [], False, home, ws, pf, a["route"], a["hooks"])
        ws = os.path.join(rd, "ws") if ws is None else ws
        home = os.path.join(rd, "home")
        g = grade(problem, cp, ws, entry, rd)
        import run_exp
        archive_ws(ws, os.path.join(run_exp.OUT, "artifacts", f"{tag[4:]}__{problem}__{arm}__r{rep}"), f"cp{cp}")
        rj = json.load(open(os.path.join(rd, "run.json")))
        rec = {**g, "rc": rj["rc"], "wall_s": rj["wall_s"], "run_id": rj["run_id"], "agy_version": rj["agy_version"],
               "stream": run_exp.stream_features(rd),
               "proxy": run_exp.proxy_features(rd) if a["route"] == "api" else {},
               "rules_files": sorted(os.path.relpath(p, ws) for p in
                                     __import__("glob").glob(os.path.join(ws, "**", "GEMINI.md"), recursive=True)
                                     + __import__("glob").glob(os.path.join(ws, "**", "AGENTS.md"), recursive=True))}
        out.append(rec)
        print(json.dumps({k: rec[k] for k in ("cp", "passed", "total")}), flush=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--problem", required=True)
    ap.add_argument("--arm", default="full")
    ap.add_argument("--checkpoints", default="all")
    ap.add_argument("--ablation", default="{}")
    ap.add_argument("--state", default="carry", choices=["carry", "fresh_home"])
    ap.add_argument("--rep", type=int, default=1)
    ap.add_argument("--tag", default="probe")
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--reference", action="store_true", help="grade the reference solution; no agy run")
    a = ap.parse_args()
    if a.reference:
        lo, hi = (int(x) for x in (a.checkpoints if a.checkpoints != "all" else "1-4").split("-"))
        res = grade_reference(a.problem, range(lo, hi + 1), os.path.join(ROOT, ".cache", "scb-reference"))
        for g in res:
            print(json.dumps({k: g[k] for k in ("problem", "cp", "passed", "failed", "total")}), flush=True)
        return res
    import yaml
    with open(os.path.join(SCB, a.problem, "config.yaml")) as f:
        cfg = yaml.safe_load(f)
    entry = cfg["entry_file"]
    cps = sorted(int(k.split("_")[1]) for k in cfg["checkpoints"])
    if a.checkpoints != "all":
        lo, hi = (int(x) for x in a.checkpoints.split("-"))
        cps = [c for c in cps if lo <= c <= hi]
    task_dir = os.path.join(ROOT, ".cache", "scb-tasks", a.problem)
    os.makedirs(os.path.join(task_dir, "repo"), exist_ok=True)
    files = os.path.join(SCB, a.problem, "files")
    if os.path.isdir(files) and not os.path.exists(os.path.join(task_dir, "repo", "files")):
        shutil.copytree(files, os.path.join(task_dir, "repo", "files"))
    results, home, ws = [], None, None
    for cp in cps:
        pf = os.path.join(task_dir, f"prompt_cp{cp}.txt")
        with open(pf, "w") as f:
            f.write(spec(a.problem, cp, entry))
        rd = agy_run.run(task_dir, f"{a.arm}-cp{cp}", json.loads(a.ablation), {}, None, a.rep, a.timeout,
                         a.tag, "high", [], False, home if a.state == "carry" else None, ws, pf)
        ws = os.path.join(rd, "ws") if ws is None else ws
        home = os.path.join(rd, "home")
        g = grade(a.problem, cp, ws, entry, rd)
        with open(os.path.join(rd, "grade.json"), "w") as f:
            json.dump(g, f)
        results.append({**g, "run_dir": rd})
        print(json.dumps(g))
    return results


if __name__ == "__main__":
    main()
