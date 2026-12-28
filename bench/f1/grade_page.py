"""Grade one Design2Code attempt: our two automatic page metrics (no LLM judge, no CLIP model).

    python bench/f1/grade_page.py <generated index.html> <reference .html>   -> JSON on stdout

Both pages are rendered by the same headless Chrome (one at a time, closed after each shot) at
1280 px wide and the reference's full height, with rick.jpg next to each.
  ssim: SSIM of the two screenshots (grayscale, resized to 640 px wide);
  text: F1 of the visible word multisets (reference HTML text vs generated HTML text);
  score: their mean (0 to 1).
"""
import collections, html.parser, json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RICK = os.path.join(ROOT, ".cache", "design2code", "rick.jpg")


class Text(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(); self.words = []; self.skip = 0
    def handle_starttag(self, tag, a):
        if tag in ("script", "style", "head", "title"): self.skip += 1
    def handle_endtag(self, tag):
        if tag in ("script", "style", "head", "title"): self.skip = max(0, self.skip - 1)
    def handle_data(self, d):
        if not self.skip: self.words += re.findall(r"\w+", d.lower())


def words(path):
    p = Text(); p.feed(open(path, errors="replace").read()); return collections.Counter(p.words)


def shot(html_file, png, height, td):
    d = tempfile.mkdtemp(dir=td)
    page = os.path.join(d, "page.html"); shutil.copy(html_file, page); shutil.copy(RICK, os.path.join(d, "rick.jpg"))
    home = os.path.join(d, "home"); os.makedirs(home)
    subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                    f"--user-data-dir={os.path.join(d, 'udd')}", f"--window-size=1280,{height}",
                    f"--screenshot={png}", "file://" + page], env={**os.environ, "HOME": home},
                   capture_output=True, timeout=90)
    return os.path.exists(png)


def grade(gen, ref):
    from PIL import Image
    import numpy as np
    from skimage.metrics import structural_similarity
    out = {"ssim": 0.0, "text": 0.0}
    if not os.path.exists(gen) or not open(gen, errors="replace").read().strip():
        out.update(score=0.0, note="no html"); return out
    g, r = words(gen), words(ref)
    inter = sum((g & r).values())
    if inter:
        p, rc = inter / sum(g.values()), inter / sum(r.values()); out["text"] = round(2 * p * rc / (p + rc), 4)
    td = tempfile.mkdtemp(dir=os.path.join(ROOT, ".cache"), prefix="gradep-")
    try:
        ref_png = os.path.join(ROOT, ".cache", "design2code", os.path.basename(ref)[:-5] + ".png")
        h = Image.open(ref_png).size[1]
        a, b = os.path.join(td, "gen.png"), os.path.join(td, "ref.png")
        if shot(ref, b, h, td) and shot(gen, a, h, td):
            im = [np.asarray(Image.open(x).convert("L").resize((640, round(640 * h / 1280)), Image.BILINEAR), dtype=float) for x in (a, b)]
            out["ssim"] = round(float(structural_similarity(im[0], im[1], data_range=255)), 4)
    finally:
        shutil.rmtree(td, ignore_errors=True)
    out["score"] = round((out["ssim"] + out["text"]) / 2, 4)
    return out


if __name__ == "__main__":
    print(json.dumps(grade(sys.argv[1], sys.argv[2])))
