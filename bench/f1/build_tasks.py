"""Build the F1 tasks (bench/tasks/f1_*): 10 ChartMimic direct-mimic charts and 4 Design2Code pages.

    python bench/f1/build_tasks.py

Sources (downloaded by scripts/setup_f1.sh into .cache, never committed):
  ChartMimic (Apache-2.0), HF ChartMimic/ChartMimic dataset-iclr.tar.gz, direct_600 split.
  Design2Code (ODC-BY), HF SALT-NLP/Design2Code at commit e2f61f6.
Selection is fixed by SEED: one chart per type in CHART_TYPES; four pages among those whose HTML
is 3 to 15 KB (a page the agent can rebuild in one session). Each task dir holds prompt.txt and
repo/ (what the agent sees); the ground truth stays in .cache and is listed in tasks.json.
"""
import json, os, random, shutil, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SEED = 20261228
CHART_TYPES = ["bar", "line", "scatter", "pie", "heatmap", "box", "violin", "errorbar", "area", "radar"]
CM = os.path.join(ROOT, ".cache", "chartmimic", "d", "direct_600")
D2C = os.path.join(ROOT, ".cache", "design2code")
D2C_REV = "e2f61f6e9d9b5ee201b81d8e0ae4d37aa13f8f25"
TASKS = os.path.join(ROOT, "bench", "tasks")

CHART_PROMPT = """target.png is a chart from a paper. Write plot.py, a Python matplotlib script that reproduces this chart as closely as you can (chart type, data, text, colors, layout), and make it save the figure to render.png. Python with matplotlib, numpy, pandas, scipy, seaborn, squarify and networkx is available as `python`. Finish when plot.py is final."""

PAGE_PROMPT = """target.png is a full-page screenshot of a web page (1280 px wide in the browser). Write index.html, a single self-contained HTML file (inline CSS, no external resources) that reproduces the page as closely as you can: layout, text, colors and sizes. Use rick.jpg for every image. Finish when index.html is final."""


def main():
    rng = random.Random(SEED)
    out = []
    for t in CHART_TYPES:
        n = sum(1 for f in os.listdir(CM) if f.startswith(t + "_") and f.endswith(".py"))
        i = rng.randint(1, n)
        ex = f"{t}_{i}"
        d = os.path.join(TASKS, f"f1_chart_{ex}")
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(os.path.join(d, "repo"))
        shutil.copy(os.path.join(CM, ex + ".png"), os.path.join(d, "repo", "target.png"))
        open(os.path.join(d, "prompt.txt"), "w").write(CHART_PROMPT + "\n")
        out.append({"task": f"f1_chart_{ex}", "kind": "chart", "source": f"ChartMimic direct_600/{ex}",
                    "gt": f".cache/chartmimic/d/direct_600/{ex}.py"})
    sizes = [l.split() for l in open(os.path.join(D2C, "sizes.tsv"))]
    pool = sorted(i for i, s in sizes if 3000 <= int(s) <= 15000)
    for pid in rng.sample(pool, 4):
        for ext in ("html", "png"):
            f = os.path.join(D2C, f"{pid}.{ext}")
            if not os.path.exists(f):
                urllib.request.urlretrieve(f"https://huggingface.co/datasets/SALT-NLP/Design2Code/resolve/{D2C_REV}/{pid}.{ext}", f)
        d = os.path.join(TASKS, f"f1_page_{pid}")
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(os.path.join(d, "repo"))
        shutil.copy(os.path.join(D2C, f"{pid}.png"), os.path.join(d, "repo", "target.png"))
        shutil.copy(os.path.join(D2C, "rick.jpg"), os.path.join(d, "repo", "rick.jpg"))
        open(os.path.join(d, "prompt.txt"), "w").write(PAGE_PROMPT + "\n")
        out.append({"task": f"f1_page_{pid}", "kind": "page", "source": f"Design2Code {pid}",
                    "gt": f".cache/design2code/{pid}.html", "gt_png": f".cache/design2code/{pid}.png"})
    json.dump(out, open(os.path.join(ROOT, "bench", "f1", "tasks.json"), "w"), indent=1)
    for t in out:
        print(t["task"], t["source"])


if __name__ == "__main__":
    main()
