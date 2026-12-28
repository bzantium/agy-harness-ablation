"""Recompute agy-stream features of finished cells from their run folders (~/.cache/aha-runs),
after a feature was added to bench/run_exp.py; the agent is not rerun and scores are untouched.

    python analysis/backfill.py results/raw/<RUN_TAG>

Run folders stay outside the repo (they hold local paths); only the derived counts are written.
"""
import glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "bench"))
RUNS = os.path.expanduser("~/.cache/aha-runs")


def main(d):
    os.environ.setdefault("RUN_TAG", os.path.basename(os.path.normpath(d)))
    import run_exp
    n = 0
    for p in sorted(glob.glob(os.path.join(d, "E*.json"))):
        data = json.load(open(p))
        if data.get("failed"):
            continue
        items = data["checkpoints"] if "checkpoints" in data else [data]
        changed = False
        for it in items:
            rd = os.path.join(RUNS, it.get("run_id", ""))
            if it.get("run_id") and os.path.isdir(rd):
                new = run_exp.stream_features(rd)
                if new != it.get("stream"):
                    it["stream"] = json.loads(json.dumps(new).replace(os.path.expanduser("~"), "~"))
                    changed = True
        if changed:
            import subprocess
            sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
            data["_backfill"] = {"git_sha": sha, "what": "stream features recomputed from the run folder"}
            json.dump(data, open(p, "w"), indent=1)
            n += 1
    print(f"updated {n} files")


if __name__ == "__main__":
    main(sys.argv[1])
