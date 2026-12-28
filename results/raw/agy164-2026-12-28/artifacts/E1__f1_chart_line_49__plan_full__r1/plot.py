import matplotlib.pyplot as plt
import numpy as np


def main():
    x = np.arange(11)

    y_growth = [1.18, 0.76, 0.61, 0.59, 0.45, 0.09, 0.23, 0.08, 0.06, 0.09, 0.05]
    y_decay = [1.07, 0.41, 0.14, 0.07, 0.03, 0.08, -0.01, 0.02, -0.04, -0.13, 0.03]
    y_osc = [0.09, 0.77, 1.14, 0.00, -0.75, -0.98, -0.13, 0.80, 1.00, 0.45, -0.63]

    fig, axes = plt.subplots(3, 1, figsize=(6, 9), dpi=120)

    specs = [
        (
            y_growth,
            "green",
            "o",
            "Growth",
            "Exponential Growth Over Time",
            (-0.2, 1.3),
            [-0.2, 0.3, 0.8, 1.3],
        ),
        (
            y_decay,
            "red",
            "x",
            "Decay",
            "Exponential Decay Over Time",
            (-0.2, 1.3),
            [-0.2, 0.3, 0.8, 1.3],
        ),
        (
            y_osc,
            "blue",
            "s",
            "Oscillation",
            "Oscillatory Behavior Over Time",
            (-1.2, 1.2),
            [-1.2, -1.0, 0.0, 1.0, 1.2],
        ),
    ]

    for ax, (y, color, marker, label, title, ylim, yticks) in zip(axes, specs):
        ax.plot(
            x,
            y,
            color=color,
            marker=marker,
            linestyle="-",
            linewidth=1.5,
            markersize=6,
            label=label,
            clip_on=False,
            zorder=3,
        )
        ax.set_title(title, pad=21.5)
        ax.set_ylabel("Value", labelpad=3.5)
        ax.set_xlim(0, 10)
        ax.set_ylim(*ylim)
        ax.set_xticks([0, 2, 4, 6, 8, 10])
        ax.set_yticks(yticks)
        ax.tick_params(color="gray")
        ax.grid(True, linestyle="--", alpha=0.5)
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.16), frameon=False)

    axes[2].set_xlabel("Time", labelpad=2.5)

    fig.subplots_adjust(left=0.12, right=0.95, top=0.932, bottom=0.06, hspace=0.387)
    fig.savefig("render.png", dpi=120, bbox_inches="tight", pad_inches=0.095)
    plt.close(fig)


if __name__ == "__main__":
    main()
