import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["text.hinting"] = "default"

x = np.arange(11)

series = [
    {
        "y": [1.18, 0.76, 0.61, 0.59, 0.45, 0.09, 0.23, 0.08, 0.06, 0.09, 0.05],
        "fmt": "go-",
        "label": "Growth",
        "title": "Exponential Growth Over Time",
        "ylim": (-0.2, 1.3),
        "yticks": [-0.2, 0.3, 0.8, 1.3],
    },
    {
        "y": [1.07, 0.41, 0.14, 0.07, 0.03, 0.08, -0.01, 0.02, -0.04, -0.13, 0.03],
        "fmt": "rx-",
        "label": "Decay",
        "title": "Exponential Decay Over Time",
        "ylim": (-0.2, 1.3),
        "yticks": [-0.2, 0.3, 0.8, 1.3],
    },
    {
        "y": [0.09, 0.77, 1.14, 0.00, -0.75, -0.98, -0.13, 0.80, 1.00, 0.45, -0.63],
        "fmt": "bs-",
        "label": "Oscillation",
        "title": "Oscillatory Behavior Over Time",
        "ylim": (-1.2, 1.2),
        "yticks": [-1.2, -1.0, 0.0, 1.0, 1.2],
    },
]

dpi = 120
fig, axes = plt.subplots(3, 1, figsize=(708 / dpi, 1067 / dpi), dpi=dpi)
fig.subplots_adjust(
    left=87.0 / 708,
    right=684.5 / 708,
    bottom=1.0 - 1004.0 / 1067,
    top=1.0 - 62.0 / 1067,
    hspace=96.5 / 249.75,
)

for ax, cfg in zip(axes, series):
    ax.plot(x, cfg["y"], cfg["fmt"], label=cfg["label"], clip_on=False)
    ax.set_title(cfg["title"], pad=21.0)
    ax.set_ylabel("Value", y=0.508)
    ax.set_xlim(0, 10)
    ax.set_xticks([0, 2, 4, 6, 8, 10])
    ax.set_ylim(*cfg["ylim"])
    ax.set_yticks(cfg["yticks"])
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1.0),
        frameon=False,
        borderaxespad=0.0,
    )
    ax.tick_params(axis="x", color="gray", length=3.0, pad=3.0)
    ax.tick_params(axis="y", color="gray", length=3.0, pad=4.0)

axes[-1].set_xlabel("Time")

fig.savefig("render.png", dpi=dpi)
plt.close(fig)
