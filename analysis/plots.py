"""Figures from results/*.tsv with plotkit: name.png and name-dark.png in docs/figures/.

    .venv/bin/python analysis/plots.py

The figures carry no title, subtitle or source line (the post's text says what each shows); the
empty band plotkit leaves above the plot is cropped by _trim_top. Every number is read from a
results file, so rerunning analysis/summary.py and analysis/why.py and then this script refreshes
them when the last API repeats land.
"""
import csv
import os
import random
from pathlib import Path

import plotkit as pk

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "docs", "figures")
ARMS = [("plan_full", "full"), ("plan_feedback_blind", "feedback-blind"), ("plan_blind", "blind")]


def tsv(name):
    with open(os.path.join(ROOT, "results", f"{name}.tsv")) as f:
        return list(csv.DictReader(f, delimiter="\t"))


def ci(s):
    lo, hi = s.strip("[]").split(",")
    return float(lo), float(hi)


def feedback_mix(size="blog"):
    """What the agent does to check its chart, per run, in each E1 arm."""
    rows = tsv("why_a1_feedback")
    get = {(r["arm"], r["feedback"]): float(r["per_run"]) for r in rows}
    t = pk.current()
    parts = [  # (label, feedback kinds, colour)
        ("measures the target in code", ["measures target in code"], t.blue),
        ("compares its render with the target in code", ["compares render to target in code"], t.aqua),
        ("asks to see an image file", ["looks at target", "looks at own image"], t.orange),
        ("measures its own render in code", ["measures own render in code"], t.gray),
    ]
    fig, ax = pk.figure(size, height=3.5, title="", left=1.75, right=0.7, top=0.75, bottom=0.55)
    pk.bare_axes(ax)
    n = len(ARMS)
    ax.set_ylim(n - 0.5, -0.5)
    totals = [sum(get.get((a, k), 0) for _, ks, _ in parts for k in ks) for a, _ in ARMS]
    ax.set_xlim(0, max(totals) * 1.12)
    ax.set_xticks([])
    ax.set_yticks(range(n), [lab for _, lab in ARMS], color=t.ink, fontsize=pk.fs(10))
    h = pk.bar_width(ax, 26, "y")
    for i, (arm, _) in enumerate(ARMS):
        vals = [sum(get.get((arm, k), 0) for k in ks) for _, ks, _ in parts]
        spans = pk.stacked_bar(ax, i, vals, [c for *_, c in parts], h, horizontal=True)
        for (a, b), v, (_, _, c) in zip(spans, vals, parts):
            pk.label_inside(ax, f"{v:.1f}", a, b, i, c, size=8.5)
        pk.value_label(ax, f"{sum(vals):.0f} a run", (sum(vals), i), 8, 0, ha="left", va="center",
                       size=9.5)  # fmt: skip
    pk.legend(ax, [(lab, c) for lab, _, c in parts], loc="lower left", bbox_to_anchor=(0, 1.0),
              ncol=2, fontsize=9)  # fmt: skip
    return fig


def output_cost(size="blog"):
    """Each ablated arm against full: render SSIM difference and cost difference, 95% CIs."""
    e1 = {(r["arm"], r["metric"]): r for r in tsv("e1") if r["tasks"] == "charts"}
    pr = {(r["arm_vs_plan_full"], r["metric"]): r for r in tsv("e1_probes")}
    t = pk.current()
    fig, axes = pk.figure(size, height=3.4, title="", ncols=2, left=1.55, right=0.5, top=0.35,
                          bottom=0.85, wspace=0.12)  # fmt: skip
    arms = ARMS[1:]
    colors = [t.blue, t.orange]
    panels = [
        ("render SSIM, arm minus full", lambda a: (float(e1[(a, "ssim")]["diff"]), *ci(e1[(a, "ssim")]["ci95"])), "{:+.2f}"),
        ("cost per run vs full (%)", lambda a: tuple(100 * v / float(pr[(a, "usd_eq")]["full_mean"]) for v in
                                                    (float(pr[(a, "usd_eq")]["diff"]), *ci(pr[(a, "usd_eq")]["ci95"]))), "{:+.0f}%"),
    ]
    for k, (ax, (xlabel, get, fmt)) in enumerate(zip(axes, panels)):
        pk.style_axes(ax, None, xlabel, grid="x", yfmt=None, xfmt=fmt.replace("%", ""), baseline=False)
        ax.axvline(0, color=t.gray, lw=1.2, zorder=1)
        vals = [get(a) for a, _ in arms]
        lo = min(v[1] for v in vals); hi = max(v[2] for v in vals)
        pad = (hi - lo) * 0.25
        ax.set_xlim(min(lo, 0) - pad, max(hi, 0) + pad * 1.6)
        pk.category_axis(ax, [lab for _, lab in arms] if k == 0 else ["", ""], axis="y")
        ax.set_ylim(len(arms) - 0.5, -0.5)
        if k == 0:
            ax.tick_params(axis="y", labelfontfamily=pk.SANS, labelcolor=t.ink, labelsize=pk.fs(10))
        else:
            ax.tick_params(axis="y", length=0)
        for i, ((mid, a, b), c) in enumerate(zip(vals, colors)):
            pk.range_dot(ax, i, a, mid, b, c)
            pk.value_label(ax, fmt.format(mid), (b, i), 8, 0, ha="left", va="center", size=9)
    return fig


def parts(size="blog"):
    """One row per removed harness part: score change (left) and cost change (right), 95% CIs."""
    labels = {  # the four parts in the post (round 2 plus E1); E2, E3 and E7 are pilots in results.md
        ("X1", "scb"): "lean prompt and tools (SlopCodeBench, tests)",
        ("X2", "tb"): "no recovery turn (Terminal-Bench, pass rate)",
        ("X5", "scb"): "thinking level low (SlopCodeBench, tests)",
        ("E1", "chart"): "no view of own renders (chart pilot, SSIM)",
    }
    got = {(r["exp"], r["tasks"]): r for r in tsv("why_parts")}
    rows = [got[k] for k in labels]
    t = pk.current()
    fig, axes = pk.figure(size, height=3.7, title="", ncols=2, left=3.25, right=0.6, top=0.35,
                          bottom=1.15, wspace=0.32)  # fmt: skip
    n = len(rows)
    panels = [
        ("score change, removed minus full", "score_diff", "ci95", 1.0, "{:+.3f}"),
        ("cost change per run (%)", "cost_change_pct", "cost_ci95", 1.0, "{:+.0f}%"),
    ]
    for k, (ax, (xlabel, col, cicol, _, fmt)) in enumerate(zip(axes, panels)):
        pk.style_axes(ax, None, xlabel, grid="x", yfmt=None, xfmt=fmt.replace("%", ""), baseline=False)
        ax.axvline(0, color=t.gray, lw=1.2, zorder=1)
        vals = [(float(r[col]), *ci(r[cicol])) for r in rows]
        lo = min(v[1] for v in vals); hi = max(v[2] for v in vals)
        pad = (hi - lo) * 0.12
        ax.set_xlim(min(lo, 0) - pad, max(hi, 0) + pad * (3.6 if k == 0 else 2.2))
        ax.set_xticks([-0.6, -0.3, 0.0] if k == 0 else [-100, -50, 0, 50])
        ax.set_ylim(n - 0.5, -0.5)
        ax.set_yticks(range(n), [labels[(r["exp"], r["tasks"])] for r in rows] if k == 0 else [""] * n)
        ax.tick_params(axis="y", length=0, labelfontfamily=pk.SANS, labelcolor=t.ink, labelsize=pk.fs(10))
        for i, ((mid, a, b), r) in enumerate(zip(vals, rows)):
            sl, sh = ci(r["ci95"])
            c = t.orange if (k == 0 and (sl > 0 or sh < 0)) else t.blue   # score panel only: the score CI excludes 0
            pk.range_dot(ax, i, a, mid, b, c)
            above = k == 0 and b < 0  # a score interval wholly below zero: label above its dot, clear of the zero line
            pk.value_label(ax, fmt.format(mid).replace("-0.000", "0.000").replace("+0.000", "0.000"),
                           (mid if above else b, i), 0 if above else 8, 11 if above else 0,
                           ha="center" if above else "left", va="bottom" if above else "center", size=9)  # fmt: skip
    # The chart has no title or note (F15), so its encodings are named on it: dot, bar, colour.
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], ls="", marker="o", ms=7, color=t.blue, label="change, removed minus full"),
               Line2D([], [], lw=6, color=t.blue, alpha=0.35, solid_capstyle="round", label="95% interval"),
               Line2D([], [], ls="", marker="o", ms=7, color=t.orange, label="score interval excludes 0 (left panel)")]
    leg = fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.6, -0.01), ncol=3, frameon=False,
                     fontsize=pk.fs(9), handlelength=1.6, columnspacing=1.4)  # fmt: skip
    for txt in leg.get_texts():
        txt.set_color(t.ink2)
    return fig


def prompt_by_call(size="blog"):
    """Prompt tokens per call on the ten charts: full vs all-lean, median over runs."""
    rows = [r for r in tsv("why_a2_input_by_call") if r["kind"] == "chart"]
    t = pk.current()
    fig, ax = pk.figure(size, height=3.8, title="", left=0.95, right=1.6, top=0.4, bottom=0.75)
    pk.style_axes(ax, "prompt tokens per call", "model call", yfmt=lambda v, _=None: f"{v / 1000:.0f}K")
    last = 20  # most runs reach call 20 in both arms (why_a2_input_by_call lists how many)
    series = [("api_full", "full", t.gray), ("api_all_lean", "all-lean", t.blue)]
    for arm, lab, c in series:
        rs = [r for r in rows if r["arm"] == arm and int(r["call"]) <= last]
        xs = [int(r["call"]) for r in rs]
        ys = [float(r["median_prompt_tokens"]) for r in rs]
        pk.line(ax, xs, ys, c, lab, lab)
        pk.value_label(ax, f"{ys[0] / 1000:.1f}K", (xs[0], ys[0]), 0, 8, size=9)
    ax.set_xlim(0.5, last + 0.5)
    ax.set_ylim(0, None)
    ax.set_xticks([1, 5, 10, 15, 20])
    return fig


def cutoff_next(size="blog"):
    """E3: the call right after a cut-off, recovery turn vs plain resend: its thinking tokens (left)
    and its output tokens (right). Both arms spend about the whole cap; the recovery turn moves part
    of it from thinking to writing."""
    rows = tsv("why_a4_next_call")
    t = pk.current()
    arms = [("api_cap8k", "recovery turn", t.blue), ("api_cap8k_plain", "plain resend", t.gray)]
    fig, axes = pk.figure(size, height=3.6, title="", ncols=2, left=1.6, right=1.45, top=0.45, bottom=1.15,
                          wspace=0.3)  # fmt: skip
    for k, (ax, col, xlabel) in enumerate(zip(axes, ("next_call_thoughts", "next_call_output"),
                                              ("thinking tokens in the next call", "output tokens in the next call"))):
        pk.style_axes(ax, None, xlabel, grid="x", yfmt=None, xfmt=lambda v, _=None: f"{v / 1000:.0f}K", baseline=False)
        ax.set_ylim(len(arms) - 0.5, -0.5)
        pk.category_axis(ax, [lab for _, lab, _ in arms] if k == 0 else ["", ""], axis="y")
        ax.tick_params(axis="y", length=0, labelfontfamily=pk.SANS, labelcolor=t.ink, labelsize=pk.fs(10))
        if k == 0:
            ax.axvline(8000, color=t.ink2, lw=1, ls=(0, (4, 3)), zorder=1)
            ax.text(8000, 1.47, " cap", color=t.ink2, fontsize=pk.fs(8.5), ha="left", va="bottom")
        rnd = random.Random(k)
        for i, (arm, _, c) in enumerate(arms):
            xs = sorted(float(r[col]) for r in rows if r["arm"] == arm)
            ys = [i + rnd.uniform(-0.22, 0.22) for _ in xs]
            ax.scatter(xs, ys, s=20, color=c, alpha=0.55, lw=0, zorder=3)
            n = len(xs)
            med = xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2
            ax.plot([med, med], [i - 0.32, i + 0.32], color=t.ink, lw=2.2, zorder=4, solid_capstyle="round")
            left = k == 0
            pk.value_label(ax, f"median {med:,.0f}", (med, i - 0.3), -6 if left else 6, 0, size=9, va="center",
                           ha="right" if left else "left", weight="bold", bbox=dict(fc=t.bg, ec="none", pad=1.5),
                           zorder=6)  # fmt: skip
        ax.set_xlim(-300, 8600)
        if k == 1:  # share of next calls cut again, per arm, at the right of each row
            for i, (arm, _, c) in enumerate(arms):
                fin = [int(r["next_call_finishes"]) for r in rows if r["arm"] == arm]
                cut = 1 - sum(fin) / len(fin)
                ax.text(8700, i, f"{cut:.0%} cut again", color=t.ink, fontsize=pk.fs(9.5), ha="left", va="center")
    from matplotlib.lines import Line2D  # encodings named on the chart (F15): dot and median tick
    handles = [Line2D([], [], ls="", marker="o", ms=6, color=t.gray, alpha=0.7, label="one call after a cut-off"),
               Line2D([], [], ls="", marker="|", ms=12, mew=2.4, color=t.ink, label="median")]
    leg = fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.55, -0.01), ncol=2, frameon=False,
                     fontsize=pk.fs(9), columnspacing=1.6)  # fmt: skip
    for txt in leg.get_texts():
        txt.set_color(t.ink2)
    return fig


def x2_sessions(size="blog"):
    """X2: every Terminal-Bench run on the three tasks where the stripped arm ran, full harness vs
    recovery turn stripped. Filled dot: the run passed; orange: the session ended in an error."""
    from matplotlib.lines import Line2D
    rows = tsv("why_x2_sessions")
    t = pk.current()
    tasks = [("tb_interleaved-vigenere", "interleaved-vigenere"), ("tb_session-window-debug", "session-window-debug"),
             ("tb_cargo-flight-dispatch", "cargo-flight-dispatch")]
    arms = [("api_full", "full harness"), ("api_plain", "recovery turn stripped")]
    fig, ax = pk.figure(size, height=2.9, title="", left=2.1, right=0.4, top=0.75, bottom=0.35)
    pk.bare_axes(ax)
    ax.set_ylim(len(tasks) - 0.5, -0.5)
    ax.set_xlim(-0.6, 7.6)
    ax.set_xticks([])
    ax.set_yticks(range(len(tasks)), [lab for _, lab in tasks], color=t.ink, fontsize=pk.fs(10))
    ax.tick_params(axis="y", length=0)
    for g, (arm, lab) in enumerate(arms):
        x0 = g * 4.5
        ax.text(x0 + 1, -0.75, lab, ha="center", va="bottom", color=t.ink2, fontsize=pk.fs(9.5))
        for i, (task, _) in enumerate(tasks):
            rs = sorted((r for r in rows if r["task"] == task and r["arm"] == arm), key=lambda r: int(r["rep"]))
            for k, r in enumerate(rs):
                c = t.blue if r["ended_normally"] == "1" else t.orange
                filled = r["passed"] == "1"
                ax.scatter([x0 + k], [i], s=170, color=c if filled else t.bg, edgecolor=c, lw=2.2, zorder=3)
    handles = [Line2D([], [], ls="", marker="o", ms=9, mfc=t.blue, mec=t.blue, label="passed"),
               Line2D([], [], ls="", marker="o", ms=9, mfc=t.bg, mec=t.blue, mew=2, label="failed, session ended normally"),
               Line2D([], [], ls="", marker="o", ms=9, mfc=t.bg, mec=t.orange, mew=2, label="session ended in an error")]
    leg = ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.42, -0.02), ncol=3, frameon=False,
                    fontsize=pk.fs(9), handletextpad=0.3, columnspacing=1.2)  # fmt: skip
    for txt in leg.get_texts():
        txt.set_color(t.ink2)
    return fig


def cap_curve(size="blog"):
    """X3: share of default-cap calls whose thinking plus output reached each smaller cap."""
    rows = tsv("why_x3_counterfactual")
    t = pk.current()
    caps = [8000, 12000, 16000, 32000, 65536]
    fig, ax = pk.figure(size, height=3.2, title="", left=1.05, right=1.9, top=0.4, bottom=0.75)
    pk.style_axes(ax, "calls the cap would cut", "output cap, thinking plus output tokens (log scale)",
                  yfmt=lambda v, _=None: f"{v:.0f}%")  # fmt: skip
    for r, c in zip(sorted(rows, key=lambda r: r["family"]), (t.blue, t.gray)):
        ys = [float(r[f"pct_at_or_over_{cap}"]) for cap in caps]
        pk.line(ax, caps, ys, c, r["family"], r["family"])
    ax.set_xscale("log")
    ax.set_xticks(caps, ["8K", "12K", "16K", "32K", "65,536\n(agy default)"])
    ax.minorticks_off()
    ax.set_ylim(0, None)
    return fig


def _trim_top(folder, margin=24):
    """Figures carry no title or source line (owner's rule): crop the empty bands plotkit leaves."""
    from PIL import Image, ImageChops
    for f in sorted(Path(folder).glob("*.png")):
        if f.name.startswith("cover"):
            continue
        im = Image.open(f)
        rgb = im.convert("RGB")
        bg = Image.new("RGB", rgb.size, rgb.getpixel((rgb.width - 1, 0)))
        box = ImageChops.difference(rgb, bg).getbbox()
        if box:
            top = max(0, box[1] - margin)
            bottom = min(im.height, box[3] + margin)
            if top > 0 or bottom < im.height:
                im.crop((0, top, im.width, bottom)).save(f)


if __name__ == "__main__":
    figs = [
        (parts, "Removing each harness part, against the full harness: the lean prompt and tools change the SlopCodeBench score by +0.001 (CI -0.004 to +0.006) at 7% less cost; stripping the recovery turn lowers the Terminal-Bench pass rate by 0.44 (CI -0.67 to -0.33, three fixed tasks, mostly one) at 21% more cost (CI -2 to +49); thinking level low changes the SlopCodeBench score by -0.002 (CI -0.019 to +0.011) at 72% less cost; in a chart pilot, refusing its own renders changes SSIM by +0.01 at 11% more cost. Bars are 95% intervals; orange marks the row whose score interval excludes zero."),
        (x2_sessions, "On interleaved-vigenere and session-window-debug every run with the full harness ended normally and 4 of 6 passed; with the recovery turn stripped all 6 ended in an error and none passed. On cargo-flight-dispatch, where nothing failed in the stripped arm, no run passed in either arm."),
        (cap_curve, "Share of calls at agy's default cap whose thinking plus output would reach a smaller cap: on SlopCodeBench 11.5% at 8K, 6.5% at 12K, 4.4% at 16K, 1.9% at 32K and none at 65,536; on Terminal-Bench 14.6%, 11.5%, 8.5%, 3.8% and 1.2%."),
        (feedback_mix, "In every arm most of Gemini's checks read the target's pixels in code (about 18 a run with the full harness, 12 measuring the target alone and 6 comparing a render with it); refusing it a look at its own renders halves its looks at images, and hiding the target too raises the target reads to 27 a run."),
        (output_cost, "Against the full harness, feedback-blind changes render SSIM by +0.01 (CI -0.02 to +0.04) at about 11% more cost; blind changes it by -0.09 (CI -0.28 to +0.02) at about a third more cost."),
        (prompt_by_call, "On the ten charts the lean rewrite starts each run at 3.7K prompt tokens instead of 11.9K, and the gap of about 8K stays fixed while the conversation grows, so by call 20 it is a small share of the prompt."),
        (cutoff_next, "After a cut-off under an 8,000-token cap, the next call thinks for a median 5,400 tokens and writes a median 286 output tokens after agy's recovery turn; after a plain resend it thinks to the cap (median 8,000) and writes nothing (median 0)."),
    ]
    out = []
    for fn, alt in figs:
        out.append(pk.render_both(fn, fn.__name__, FIG, alt=alt))
    _trim_top(FIG)
    for r in out:
        print(r.picture("docs/figures/"))
