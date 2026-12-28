import numpy as np
import matplotlib.pyplot as plt


def main():
    x = np.arange(11)

    growth = np.array([1.18, 0.76, 0.61, 0.59, 0.45, 0.09, 0.23, 0.08, 0.06, 0.09, 0.05])
    decay = np.array([1.07, 0.41, 0.14, 0.07, 0.03, 0.08, -0.01, 0.02, -0.04, -0.13, 0.03])
    oscillation = np.array([0.09, 0.77, 1.14, 0.00, -0.75, -0.97, -0.13, 0.80, 1.00, 0.45, -0.63])

    fig, axes = plt.subplots(3, 1, figsize=(6, 9), dpi=120)

    panels = [
        (
            axes[0],
            growth,
            "g-o",
            "Growth",
            "Exponential Growth Over Time",
            (-0.2, 1.3),
            [-0.2, 0.3, 0.8, 1.3],
            1.0,
        ),
        (
            axes[1],
            decay,
            "r-x",
            "Decay",
            "Exponential Decay Over Time",
            (-0.2, 1.3),
            [-0.2, 0.3, 0.8, 1.3],
            1.5,
        ),
        (
            axes[2],
            oscillation,
            "b-s",
            "Oscillation",
            "Oscillatory Behavior Over Time",
            (-1.2, 1.2),
            [-1.2, -1.0, 0.0, 1.0, 1.2],
            1.5,
        ),
    ]

    for ax, y, fmt, label, title, ylim, yticks, mew in panels:
        ax.plot(
            x,
            y,
            fmt,
            label=label,
            linewidth=1.5,
            markersize=6,
            markeredgewidth=mew,
            clip_on=False,
            zorder=3,
        )
        ax.set_title(title, pad=21)
        ax.set_ylabel("Value", labelpad=2.5)
        ax.set_xlim(0, 10)
        ax.set_xticks([0, 2, 4, 6, 8, 10])
        ax.set_ylim(*ylim)
        ax.set_yticks(yticks)
        ax.grid(True, linestyle="--", alpha=0.5)
        ax.legend(
            loc="lower center",
            bbox_to_anchor=(0.5, 1.0),
            frameon=False,
            borderaxespad=0.0,
        )
        ax.tick_params(axis="x", color="gray", length=3, pad=2.5)
        ax.tick_params(axis="y", color="gray", length=3, pad=4.0)

    axes[2].set_xlabel("Time", labelpad=2.5)

    fig.subplots_adjust(left=0.135, right=0.965, top=0.942, bottom=0.070, hspace=0.388)
    fig.savefig("render.png", dpi=120, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)


if __name__ == "__main__":
    main()
