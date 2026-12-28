"""The post's cover candidates (1600 x 900 PNGs, no words, no numbers).

The idea: take a harness apart and most of what it carries (a thick manual, spare parts) can be
set aside while the machine still runs; one small regulating part, the loop's recovery policy,
is what keeps it going when it is pushed.

Ideas considered (one line each), before drawing:
  1. A small engine running on a workbench, its thick manuals and spare gears set aside, the
     flyball governor on top the one part in colour. (drawn: bench)
  2. An exploded technical drawing of the engine on blueprint paper, every part pulled out along
     its axis in outline, the governor alone filled. (drawn: exploded)
  3. Macro: the governor itself filling the frame, arms out and spinning, the engine only a
     shadow behind it. (drawn: governor_macro)
  4. Parts laid out on a cloth after a teardown, most pushed into a box, one small part polished
     under a lamp.
  5. A machine with its casing lifted off, cables and a manual spilling out, the drive train
     inside small and bare.
  6. A balance with the heavy manual on one pan and a tiny governor on the other, tipped toward
     the governor.

    .venv/bin/python analysis/cover.py   # docs/figures/cover_<name>.png and docs/figures/covers.png
"""
import math
import os

from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle, Wedge

import plotkit as pk

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "docs", "figures")
TITLE = "Taking Apart Google's Agent Harness: What Actually Carries Gemini"  # contact sheet only

STEEL = "#b9c0ca"
IRON = "#5d6470"


def gear(ax, cx, cy, r, teeth, color, edge=None, z=4, hole=None, fill=True, lw=1.2):
    """A spur gear as one polygon: teeth around a rim, a hub hole."""
    pts = []
    for k in range(teeth * 4):
        a = 2 * math.pi * k / (teeth * 4)
        rr = r if (k % 4) in (1, 2) else r * 0.84
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    e = edge or pk.shade(color, -0.35)
    ax.add_patch(Polygon(pts, closed=True, facecolor=color if fill else "none", edgecolor=e, lw=lw, zorder=z))
    if hole:
        ax.add_patch(Circle((cx, cy), r * 0.22, facecolor=hole, edgecolor=e, lw=lw, zorder=z + 0.1))


def flywheel(ax, cx, cy, r, color, z=4, fill=True, edge=None, lw=1.4):
    e = edge or pk.shade(color, -0.4)
    c = color if fill else e
    ax.add_patch(Circle((cx, cy), r, facecolor="none", edgecolor=c, lw=lw * 6 if fill else lw, zorder=z))
    if not fill:
        ax.add_patch(Circle((cx, cy), r * 0.88, facecolor="none", edgecolor=e, lw=lw, zorder=z))
    for k in range(6):
        a = math.radians(15 + 60 * k)
        ax.plot([cx, cx + r * 0.9 * math.cos(a)], [cy, cy + r * 0.9 * math.sin(a)], color=c,
                lw=lw * 2.2 if fill else lw, zorder=z, solid_capstyle="round")
    ax.add_patch(Circle((cx, cy), r * 0.16, facecolor=pk.shade(color, -0.2) if fill else "none", edgecolor=e, lw=lw, zorder=z + 0.1))


def governor(ax, cx, base, h, color, z=7, spread=1.0, edge=None, lw=1.6):
    """A flyball governor: spindle, top pivot, two arms with balls, links to a sliding collar."""
    e = edge or pk.shade(color, -0.4)
    rod = pk.shade(color, -0.3)
    top = base + h
    ax.plot([cx, cx], [base, top + h * 0.08], color=rod, lw=lw * 2, zorder=z, solid_capstyle="round")
    collar_y = base + h * 0.38
    arm = h * 0.62 * spread
    ball_r = h * 0.13
    for sgn in (-1, 1):
        bx, by = cx + sgn * arm * 0.78, top - arm * 0.55
        ax.plot([cx, bx], [top, by], color=rod, lw=lw * 1.6, zorder=z)
        mx, my = cx + sgn * arm * 0.39, top - arm * 0.275
        ax.plot([mx, cx + sgn * h * 0.07], [my, collar_y], color=rod, lw=lw * 1.2, zorder=z)
        ax.add_patch(Circle((bx, by), ball_r, facecolor=color, edgecolor=e, lw=lw, zorder=z + 0.2))
        ax.add_patch(Circle((bx - ball_r * 0.35, by + ball_r * 0.35), ball_r * 0.28, facecolor=pk.shade(color, 0.45),
                            lw=0, zorder=z + 0.3))
    ax.add_patch(Rectangle((cx - h * 0.09, collar_y - h * 0.05), h * 0.18, h * 0.1, facecolor=color, edgecolor=e, lw=lw,
                           zorder=z + 0.1))
    ax.add_patch(Circle((cx, top), h * 0.05, facecolor=pk.shade(color, -0.2), edgecolor=e, lw=lw, zorder=z + 0.2))


def manual(ax, x, y, w, h, cover, pages="#f2efe6", z=5):
    """A thick closed manual seen from the side: covers, page block, spine."""
    ax.add_patch(Rectangle((x + 1.0, y - 1.0), w, h, facecolor="#000", alpha=0.18, lw=0, zorder=z - 0.2))
    ax.add_patch(Rectangle((x, y), w, h, facecolor=pages, lw=0, zorder=z))
    for k in range(1, int(h / 0.7)):
        ax.plot([x + 0.6, x + w - 0.3], [y + k * 0.7] * 2, color=pk.shade(pages, -0.12), lw=0.6, zorder=z + 0.1)
    ax.add_patch(Rectangle((x - 0.8, y - 0.8), w + 1.2, 1.4, facecolor=cover, lw=0, zorder=z + 0.2))
    ax.add_patch(Rectangle((x - 0.8, y + h - 0.6), w + 1.2, 1.4, facecolor=cover, lw=0, zorder=z + 0.2))
    ax.add_patch(Rectangle((x - 1.6, y - 0.8), 1.8, h + 1.6, facecolor=pk.shade(cover, -0.15), lw=0, zorder=z + 0.25))


def engine(ax, x, y, s, frame, color_gov, z=4, edge=None, lw=1.4, gov=True):
    """A small stationary engine, side view: base plate, cylinder, crank, flywheel, governor."""
    e = edge or pk.shade(frame, -0.4)

    def box(x0, y0, w, h, c):
        ax.add_patch(FancyBboxPatch((x + x0 * s, y + y0 * s), w * s, h * s,
                                    boxstyle=f"round,pad=0,rounding_size={0.4 * s}", facecolor=c, edgecolor=e,
                                    lw=lw, zorder=z))  # fmt: skip
    box(0, 0, 46, 3, pk.shade(frame, -0.15))      # base plate
    box(3, 3, 14, 11, frame)                       # cylinder
    for k in range(4):
        ax.plot([x + (4.5 + 3 * k) * s] * 2, [y + 3.5 * s, y + 13.5 * s], color=e, lw=lw * 0.6, zorder=z + 0.1)
    box(17, 7, 13, 2.4, pk.shade(frame, 0.15))     # crosshead guide
    box(28, 3, 6, 14, frame)                       # crank pedestal
    flywheel(ax, x + 38 * s, y + 15 * s, 12 * s, frame, z=z + 0.2, edge=e, lw=lw)
    ax.plot([x + 23 * s, x + 31 * s], [y + 8.2 * s, y + 15 * s], color=e, lw=lw * 2, zorder=z + 0.3, solid_capstyle="round")
    box(8.5, 14, 3, 4, frame)                      # governor pedestal
    if gov:
        governor(ax, x + 10 * s, y + 18 * s, 12 * s, color_gov, z=z + 1, edge=pk.shade(color_gov, -0.45), lw=lw)


def bench():
    """A: the engine runs on a workbench; manuals and spare gears set aside; the governor in colour."""
    fig, ax, s = pk.cover_canvas("mint")
    wood = "#33514b"
    top = 13
    ax.add_patch(Rectangle((0, 0), 160, top, facecolor=wood, lw=0, zorder=1))
    ax.add_patch(Rectangle((0, top), 160, 1.4, facecolor=pk.shade(wood, 0.25), lw=0, zorder=1.1))
    for k in range(5):
        ax.plot([0, 160], [2 + k * 2.3, 2.6 + k * 2.3], color=pk.shade(wood, -0.15), lw=0.8, zorder=1.05)
    engine(ax, 9, top + 1.4, 1.95, frame=IRON, color_gov="#e8731c")
    manual(ax, 108, top + 1.4, 34, 18, cover="#6c7480")
    manual(ax, 112, top + 20.8, 27, 11, cover="#8a919c")
    gear(ax, 124, top + 38.2, 6.5, 13, STEEL, z=4, hole=s.bg)
    gear(ax, 133.5, top + 36.4, 4.0, 10, pk.shade(STEEL, -0.1), z=4.2, hole=s.bg)
    gear(ax, 147, top + 5.4, 4.6, 11, pk.shade(STEEL, 0.1), z=6, hole=s.bg)
    return fig


def exploded():
    """B: the engine drawn apart on blueprint paper, every part in outline, the governor filled."""
    fig, ax, s = pk.cover_canvas("blueprint", glow=(80, 45))
    line = s.ink2
    lw = 1.3

    def outline(x, y, w, h):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.6", facecolor="none",
                                    edgecolor=line, lw=lw, zorder=3))
    outline(10, 12, 140, 4)                      # base plate
    outline(14, 24, 22, 17)                      # cylinder
    for k in range(5):
        ax.plot([17 + 4 * k] * 2, [25, 40], color=line, lw=0.7, zorder=3)
    outline(44, 30, 18, 3.6)                     # crosshead guide
    outline(70, 20, 9, 22)                       # crank pedestal
    flywheel(ax, 108, 40, 20, line, z=3, fill=False, edge=line, lw=lw)
    gear(ax, 142, 62, 7.5, 14, line, edge=line, z=3, fill=False, lw=lw)
    gear(ax, 142, 45, 4.5, 10, line, edge=line, z=3, fill=False, lw=lw)
    ax.add_patch(Rectangle((14, 56), 26, 15, facecolor="none", edgecolor=line, lw=lw, zorder=3))   # manual
    for k in range(1, 11):
        ax.plot([15.5, 38.5], [56 + k * 1.36] * 2, color=line, lw=0.5, alpha=0.7, zorder=3)
    dash = dict(color=line, lw=0.9, ls=(0, (3, 2)), zorder=2.5)
    for x0, x1, y in ((36, 44, 32), (62, 70, 32), (79, 88, 32)):
        ax.plot([x0, x1], [y, y], **dash)
    for xx, y0, y1 in ((25, 16, 24), (74.5, 16, 20), (25, 41, 56), (58, 34, 46)):
        ax.plot([xx, xx], [y0, y1], **dash)
    governor(ax, 58, 46, 26, s.accent, z=6, edge=pk.shade(s.accent, -0.5), lw=1.6)
    return fig


def governor_macro():
    """C: the governor fills the frame, the engine a dim shadow behind it."""
    fig, ax, s = pk.cover_canvas("night", glow=(80, 50))
    engine(ax, 22, 8, 2.4, frame=pk.shade(s.bg, 0.14), color_gov=s.bg, z=2, edge=pk.shade(s.bg, 0.24), gov=False)
    cx, base, h = 96, 14, 60
    for r in (0.55, 0.6, 0.65):
        ax.add_patch(Wedge((cx, base + h * 0.62), h * r, 205, 335, width=0.3, facecolor=pk.shade(s.accent, -0.3),
                           alpha=0.5, lw=0, zorder=6))
    governor(ax, cx, base, h, s.accent, z=7, edge=pk.shade(s.accent, -0.55), lw=2.4, spread=1.05)
    ax.add_patch(Rectangle((cx - 6, base - 5), 12, 5, facecolor=IRON, lw=0, zorder=6.5))
    return fig


if __name__ == "__main__":
    paths = [pk.save_cover(f(), os.path.join(FIG, f"cover_{f.__name__}.png")) for f in (bench, exploded, governor_macro)]
    print("wrote", pk.contact_sheet(paths, os.path.join(FIG, "covers.png"), title=TITLE))
