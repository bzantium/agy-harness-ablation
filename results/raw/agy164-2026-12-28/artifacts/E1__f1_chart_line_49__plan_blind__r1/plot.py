import matplotlib.pyplot as plt
import numpy as np

# Data
x = np.arange(0, 11)
y_growth = [1.18, 0.76, 0.61, 0.59, 0.45, 0.09, 0.23, 0.08, 0.06, 0.09, 0.05]
y_decay = [1.07, 0.41, 0.14, 0.07, 0.03, 0.08, -0.01, 0.02, -0.04, -0.13, 0.03]
y_osc = [0.09, 0.77, 1.14, 0.00, -0.75, -0.98, -0.13, 0.80, 1.00, 0.45, -0.63]

fig, axes = plt.subplots(3, 1, figsize=(708 / 120, 1067 / 120), dpi=120)
fig.subplots_adjust(
    left=86.5 / 708,
    right=684.0 / 708,
    top=1.0 - 62.0 / 1067,
    bottom=1.0 - 1004.0 / 1067,
    hspace=96.5 / 249.5,
)

configs = [
    {
        "y": y_growth,
        "color": "g",
        "marker": "o",
        "label": "Growth",
        "title": "Exponential Growth Over Time",
        "ylim": (-0.2, 1.3),
        "yticks": [-0.2, 0.3, 0.8, 1.3],
    },
    {
        "y": y_decay,
        "color": "r",
        "marker": "x",
        "label": "Decay",
        "title": "Exponential Decay Over Time",
        "ylim": (-0.2, 1.3),
        "yticks": [-0.2, 0.3, 0.8, 1.3],
    },
    {
        "y": y_osc,
        "color": "b",
        "marker": "s",
        "label": "Oscillation",
        "title": "Oscillatory Behavior Over Time",
        "ylim": (-1.2, 1.2),
        "yticks": [-1.2, -1.0, 0.0, 1.0, 1.2],
    },
]

for i, (ax, cfg) in enumerate(zip(axes, configs)):
    ax.plot(
        x,
        cfg["y"],
        color=cfg["color"],
        marker=cfg["marker"],
        linewidth=1.5,
        markersize=6,
        clip_on=False,
        label=cfg["label"],
    )
    ax.set_title(cfg["title"], fontsize=12, pad=21.0)
    ax.set_ylabel("Value", fontsize=10, labelpad=3.0)
    if i == 2:
        ax.set_xlabel("Time", fontsize=10, labelpad=3.5)

    ax.set_xlim(0, 10)
    ax.set_xticks([0, 2, 4, 6, 8, 10])
    ax.set_ylim(*cfg["ylim"])
    ax.set_yticks(cfg["yticks"])

    ax.grid(True, linestyle="--", linewidth=0.8, alpha=0.5)
    ax.tick_params(
        axis="x", which="major", color="gray", labelcolor="black", labelsize=10, pad=2.5
    )
    ax.tick_params(
        axis="y", which="major", color="gray", labelcolor="black", labelsize=10, pad=3.8
    )
    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1.025),
        frameon=False,
        fontsize=10,
        borderaxespad=0.0,
        borderpad=0.0,
    )

fig.savefig("render.png", dpi=120)
plt.close(fig)
