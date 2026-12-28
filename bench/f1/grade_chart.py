"""Grade one ChartMimic direct-mimic attempt with ChartMimic's own low-level evaluators.

    python bench/f1/grade_chart.py <generated plot.py> <ground-truth .py>   -> JSON on stdout

Uses the evaluators of github.com/ChartMimic/ChartMimic (Apache-2.0) at a pinned commit, cloned
into .cache/chartmimic-gh (scripts/setup_f1.sh). Text, chart type, color and layout F1 as in the
paper; `score` is their mean (0 to 1). Every savefig in the generated code is pointed at the
ground truth's PDF name, as the evaluators expect. Runs in .cache/f1-venv (pinned matplotlib 3.8.4).
"""
import contextlib, io, json, os, re, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CM = os.path.join(ROOT, ".cache", "chartmimic-gh")
VENV = os.path.join(ROOT, ".cache", "f1-venv", "bin")


def render_png(code_file, png, td):
    """Run a chart script with every savefig pointed at png (100 dpi, tight box)."""
    import subprocess
    code = open(code_file).read()
    code = re.sub(r"\.savefig\((?:[^()]|\([^()]*\))*\)", f'.savefig("{png}", dpi=100, bbox_inches="tight")', code)
    f = os.path.join(td, "render_" + os.path.basename(png) + ".py")
    open(f, "w").write(code)
    subprocess.run([os.path.join(VENV, "python"), f], cwd=td, capture_output=True, timeout=120,
                   env={**os.environ, "MPLBACKEND": "Agg"})
    return os.path.exists(png)


def pixel_ssim(gen, gt, td):
    """Secondary metric (ours, not ChartMimic's): SSIM of the two renders, grayscale, 512x512.
    The code-trace metrics ignore data positions; this one does not."""
    from PIL import Image
    import numpy as np
    from skimage.metrics import structural_similarity
    a, b = os.path.join(td, "gen.png"), os.path.join(td, "gt.png")
    if not (render_png(gt, b, td) and render_png(gen, a, td)):
        return 0.0
    im = [np.asarray(Image.open(x).convert("L").resize((512, 512), Image.BILINEAR), dtype=float) for x in (a, b)]
    return round(float(structural_similarity(im[0], im[1], data_range=255)), 4)


def grade(gen_file, gt_file):
    name = os.path.basename(gt_file)[:-3]
    td = tempfile.mkdtemp(dir=os.path.join(ROOT, ".cache"), prefix="grade-")
    try:
        for sub in ("eval_configs", "chart2code"):  # the evaluators read both under PROJECT_PATH
            os.symlink(os.path.join(CM, sub), os.path.join(td, sub))
        gt = os.path.join(td, f"{name}.py")
        shutil.copy(gt_file, gt)
        code = open(gen_file, errors="replace").read() if os.path.exists(gen_file) else ""
        if not code.strip():
            return {"score": 0.0, "text": 0.0, "type": 0.0, "color": 0.0, "layout": 0.0, "note": "no code"}
        code = re.sub(r"\.savefig\((?:[^()]|\([^()]*\))*\)", f'.savefig("{name}.pdf")', code)
        code = re.sub(r"\bplt\.show\(\s*\)", "pass", code)
        # The evaluators read plt.gcf() after the script ends, so a figure closed after saving
        # would score as empty; closing is neutralized (same for every arm).
        code = re.sub(r"\b(plt|matplotlib\.pyplot)\.close\([^()]*\)", "None", code)
        if ".savefig(" not in code:
            code += f'\nimport matplotlib.pyplot as plt\nplt.savefig("{name}.pdf")\n'
        gen_dir = os.path.join(td, "gen"); os.makedirs(gen_dir)
        gen = os.path.join(gen_dir, f"{name}.py")
        open(gen, "w").write(code)
        os.environ["PROJECT_PATH"] = td
        os.environ["PATH"] = VENV + ":" + os.environ.get("PATH", "")
        os.environ["MPLBACKEND"] = "Agg"
        sys.path[:0] = [os.path.join(CM, "chart2code"), CM]
        cwd = os.getcwd(); os.chdir(td)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                from utils.evaluator.text_evaluator import TextEvaluator
                from utils.evaluator.chart_type_evaluator import ChartTypeEvaluator
                from utils.evaluator.color_evaluator import ColorEvaluator
                from utils.evaluator.layout_evaluator import LayoutEvaluator
                out = {}
                for key, ev in (("text", TextEvaluator(use_position=False, use_axs=False)),
                                ("type", ChartTypeEvaluator()), ("color", ColorEvaluator()),
                                ("layout", LayoutEvaluator())):
                    try:
                        ev(generation_code_file=gen, golden_code_file=gt)
                        out[key] = float(ev.metrics["f1"])
                    except Exception as e:  # an evaluator crash on bad code scores 0 for that metric
                        out[key] = 0.0
                        out.setdefault("errors", []).append(f"{key}: {type(e).__name__}")
        finally:
            os.chdir(cwd)
        out["score"] = round(sum(out[k] for k in ("text", "type", "color", "layout")) / 4, 4)
        out["ssim"] = pixel_ssim(gen, gt, td)
        return out
    finally:
        shutil.rmtree(td, ignore_errors=True)


if __name__ == "__main__":
    print(json.dumps(grade(sys.argv[1], sys.argv[2])))
