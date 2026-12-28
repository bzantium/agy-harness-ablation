"""Recompute agy-stream and proxy-log features of finished cells from their run folders
(~/.cache/aha-runs), after a feature was added to bench/run_exp.py (X4 context counts, natural
events per call); the agent is not rerun and scores are untouched. Only the keys in STREAM_KEYS
and PROXY_KEYS are written, the rest stay as recorded. Idempotent: a second run updates 0 files.

    python analysis/backfill.py results/raw/<RUN_TAG>

Run folders stay outside the repo (they hold local paths); only the derived counts are written.
"""
import glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "bench"))
RUNS = os.path.expanduser("~/.cache/aha-runs")
STREAM_KEYS = ("truncated_outputs", "compactions", "max_prompt_tokens")   # X4
PROXY_KEYS = ("events",)                                                   # natural events per call


def main(d):
    os.environ.setdefault("RUN_TAG", os.path.basename(os.path.normpath(d)))
    import run_exp
    n = 0
    home = os.path.expanduser("~")
    for p in sorted(glob.glob(os.path.join(d, "E*.json")) + glob.glob(os.path.join(d, "X*.json"))):
        data = json.load(open(p))
        if data.get("failed"):
            continue
        api = (data.get("_run") or {}).get("route") == "api"
        items = data["checkpoints"] if "checkpoints" in data else [data]
        changed = False
        for it in items:
            rd = os.path.join(RUNS, it.get("run_id", ""))
            if not (it.get("run_id") and os.path.isdir(rd)):
                continue
            # Only the named keys are written: run folders lose their HOME (and the hook log in it)
            # when pruned, so the other features are kept as they were recorded.
            todo = [("stream", run_exp.stream_features, STREAM_KEYS)]
            if api:
                todo.append(("proxy", run_exp.proxy_features, PROXY_KEYS))
            for key, fn, names in todo:
                new = json.loads(json.dumps(fn(rd)).replace(home, "~"))
                cur = it.setdefault(key, {})
                for k in names:
                    if k in new and cur.get(k) != new[k]:
                        cur[k] = new[k]
                        changed = True
        if changed:
            import subprocess
            sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
            data["_backfill_x4"] = {"git_sha": sha, "what": "X4 context counts and natural events added from the run folder"}
            json.dump(data, open(p, "w"), indent=1)
            n += 1
    print(f"updated {n} files")


if __name__ == "__main__":
    main(sys.argv[1])
