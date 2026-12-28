import numpy as np
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = True

W_PX, H_PX = 708, 1067
DPI = 100

fig = plt.figure(figsize=(W_PX / DPI, H_PX / DPI), dpi=DPI, facecolor="white")

x = np.arange(11)

subplots_spec = [
    {
        "top_px": 62.45,
        "bot_px": 311.45,
        "y": [1.18, 0.76, 0.61, 0.59, 0.45, 0.09, 0.23, 0.08, 0.06, 0.09, 0.05],
        "ylim": (-0.2, 1.3),
        "yticks": [-0.2, 0.3, 0.8, 1.3],
        "color": "#008000",
        "marker": "o",
        "markersize": 7.9,
        "mew": 0.0,
        "title": "Exponential Growth Over Time",
        "label": "Growth",
        "xlabel": None,
    },
    {
        "top_px": 408.45,
        "bot_px": 657.45,
        "y": [1.07, 0.41, 0.14, 0.07, 0.03, 0.08, -0.01, 0.02, -0.04, -0.13, 0.03],
        "ylim": (-0.2, 1.3),
        "yticks": [-0.2, 0.3, 0.8, 1.3],
        "color": "#ff0000",
        "marker": "x",
        "markersize": 6.4,
        "mew": 1.5,
        "title": "Exponential Decay Over Time",
        "label": "Decay",
        "xlabel": None,
    },
    {
        "top_px": 754.45,
        "bot_px": 1004.45,
        "y": [0.092, 0.771, 1.140, 0.001, -0.747, -0.978, -0.129, 0.800, 1.000, 0.453, -0.625],
        "ylim": (-1.2, 1.2),
        "yticks": [-1.2, -1.0, 0.0, 1.0, 1.2],
        "color": "#0000ff",
        "marker": "s",
        "markersize": 8.2,
        "mew": 0.0,
        "title": "Oscillatory Behavior Over Time",
        "label": "Oscillation",
        "xlabel": "Time",
    },
]

left_frac = 86.55 / W_PX
width_frac = 597.5 / W_PX

for spec in subplots_spec:
    bottom_frac = 1.0 - spec["bot_px"] / H_PX
    height_frac = (spec["bot_px"] - spec["top_px"]) / H_PX
    ax = fig.add_axes([left_frac, bottom_frac, width_frac, height_frac])

    ax.set_facecolor("white")
    ax.set_axisbelow(True)

    # Spines
    for spine in ax.spines.values():
        spine.set_color("black")
        spine.set_linewidth(0.8)

    # Gridlines (dashed gray: 5px on, 2px off)
    ax.grid(
        True,
        which="major",
        color="#d7d7d7",
        linestyle=(0, (3.8, 2.5)),
        linewidth=0.8,
        zorder=0,
    )

    # Limits and ticks
    ax.set_xlim(0, 10)
    ax.set_xticks([0, 2, 4, 6, 8, 10])
    ax.set_ylim(*spec["ylim"])
    ax.set_yticks(spec["yticks"])
    ax.set_yticklabels([f"{v:.1f}".replace("-", "\u2212") for v in spec["yticks"]])

    ax.tick_params(
        axis="y",
        which="major",
        direction="out",
        length=4.3,
        width=0.8,
        color="#808080",
        labelcolor="black",
        labelsize=12.2,
        pad=4.0,
        right=False,
    )
    ax.tick_params(
        axis="x",
        which="major",
        direction="out",
        length=4.3,
        width=0.8,
        color="#808080",
        labelcolor="black",
        labelsize=12.2,
        pad=3.2,
        top=False,
    )

    # Plot line and markers (unclipped so boundary markers at x=0 and x=10 render over spines)
    ax.plot(
        x,
        spec["y"],
        color=spec["color"],
        linewidth=1.85,
        marker=spec["marker"],
        markersize=spec["markersize"],
        markeredgewidth=spec["mew"],
        markeredgecolor=spec["color"],
        markerfacecolor=spec["color"],
        label=spec["label"],
        clip_on=False,
        zorder=5,
    )

    # Title
    ax.set_title(spec["title"], fontsize=14.3, color="black", pad=25.5)

    # Legend centered between title and top spine
    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1.020),
        frameon=False,
        fontsize=12.2,
        handlelength=1.95,
        handletextpad=0.72,
        borderaxespad=0.0,
        borderpad=0.0,
    )

    # Labels
    ax.set_ylabel("Value", fontsize=12.2, color="black", labelpad=3.0)
    if spec["xlabel"] is not None:
        ax.set_xlabel(spec["xlabel"], fontsize=12.2, color="black", labelpad=3.2)

fig.savefig("render.png", dpi=DPI, facecolor="white")
plt.close(fig)
