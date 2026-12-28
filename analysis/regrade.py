"""CPU check: grade the agent's saved F1 code again and compare with the stored scores.

    python analysis/regrade.py results/raw/<RUN_TAG> [--limit N]

Needs scripts/setup_data.sh (ground truth, ChartMimic evaluators, the grading venv). Pages also
need google-chrome. Prints one line per cell and the largest difference; F2 workspaces are
regraded from results/raw/<RUN_TAG>/artifacts/*/cp<N>.tar.gz with the problem's own tests.
"""
import argparse, glob, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = os.path.join(ROOT, ".cache", "f1-venv", "bin", "python")
TASKS = {t["task"]: t for t in json.load(open(os.path.join(ROOT, "bench", "f1", "tasks.json")))}


def regrade_scb(p, d, run_dir):
    """Untar each checkpoint's archived workspace and rerun that checkpoint's hidden tests."""
    import tarfile, tempfile
    sys.path.insert(0, os.path.join(ROOT, "bench"))
    import scb, yaml
    task = d["_run"]["task"]
    entry = yaml.safe_load(open(os.path.join(scb.SCB, task, "config.yaml")))["entry_file"]
    art = os.path.join(run_dir, "artifacts", os.path.basename(p)[:-5])
    worst = 0.0
    for cp in d["checkpoints"]:
        tar = os.path.join(art, f"cp{cp['cp']}.tar.gz")
        if not os.path.exists(tar):
            print(f"{os.path.basename(p)[:-5]} cp{cp['cp']}: no archived workspace (run before archiving was added)")
            return None
        with tempfile.TemporaryDirectory(dir=os.path.join(ROOT, ".cache")) as td:
            ws = os.path.join(td, "ws"); os.makedirs(ws)
            tarfile.open(tar).extractall(ws, filter="data")
            g = scb.grade(task, cp["cp"], ws, entry, td)
        worst = max(worst, abs(g["passed"] - cp["passed"]) / max(cp["total"], 1))
        print(f"{os.path.basename(p)[:-5]} cp{cp['cp']}: stored {cp['passed']}/{cp['total']} regraded {g['passed']}/{g['total']}")
    return worst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--kind", default="chart", choices=["chart", "page", "scb", "all"])
    a = ap.parse_args()
    worst, n = 0.0, 0
    for p in sorted(glob.glob(os.path.join(a.run_dir, "E*.json"))):
        d = json.load(open(p))
        task = d.get("_run", {}).get("task")
        if "checkpoints" in d and a.kind in ("scb", "all"):
            w = regrade_scb(p, d, a.run_dir)
            if w is not None:
                worst = max(worst, w); n += 1
            if a.limit and n >= a.limit:
                break
            continue
        if d.get("failed") or task not in TASKS:
            continue
        t = TASKS[task]
        if a.kind != "all" and t["kind"] != a.kind:
            continue
        art = os.path.join(a.run_dir, "artifacts", os.path.basename(p)[:-5])
        gen = os.path.join(art, "plot.py" if t["kind"] == "chart" else "index.html")
        script = os.path.join(ROOT, "bench", "f1", f"grade_{t['kind']}.py")
        out = subprocess.run([PY, script, gen, os.path.join(ROOT, t["gt"])], capture_output=True, text=True, cwd=ROOT)
        g = json.loads(out.stdout.strip().splitlines()[-1])
        diff = abs(g["score"] - (d.get("score") or 0))
        worst = max(worst, diff)
        print(f"{os.path.basename(p)[:-5]}: stored {d.get('score')} regraded {g['score']}")
        n += 1
        if a.limit and n >= a.limit:
            break
    print(f"{n} cells regraded; largest difference {worst:.4f}")
    sys.exit(0 if worst < 1e-3 else 1)


if __name__ == "__main__":
    main()
