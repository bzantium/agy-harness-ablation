import matplotlib.pyplot as plt
import numpy as np


def main():
    np.random.seed(0)
    x = np.linspace(0, 10, 11)
    y1 = np.exp(-x / 3) + np.random.normal(0, 0.1, size=x.shape)
    y2 = np.exp(-x) + np.random.normal(0, 0.05, size=x.shape)
    y3 = np.sin(x) + np.random.normal(0, 0.1, size=x.shape)

    fig, axes = plt.subplots(3, 1, figsize=(6, 9), dpi=120)

    configs = [
        (
            axes[0],
            y1,
            "green",
            "o",
            "Growth",
            "Exponential Growth Over Time",
            (-0.2, 1.3),
            [-0.2, 0.3, 0.8, 1.3],
        ),
        (
            axes[1],
            y2,
            "red",
            "x",
            "Decay",
            "Exponential Decay Over Time",
            (-0.2, 1.3),
            [-0.2, 0.3, 0.8, 1.3],
        ),
        (
            axes[2],
            y3,
            "blue",
            "s",
            "Oscillation",
            "Oscillatory Behavior Over Time",
            (-1.2, 1.2),
            [-1.2, -1.0, 0.0, 1.0, 1.2],
        ),
    ]

    for i, (ax, y, color, marker, label, title, ylim, yticks) in enumerate(configs):
        ax.plot(x, y, color=color, marker=marker, label=label, clip_on=False, zorder=3)
        ax.set_title(title, pad=21.0)
        ax.set_ylabel("Value")
        ax.set_xlim(0, 10)
        ax.set_xticks([0, 2, 4, 6, 8, 10])
        ax.set_ylim(*ylim)
        ax.set_yticks(yticks)
        ax.grid(True, linestyle="--", alpha=0.5)
        ax.tick_params(color="gray", length=3.0, pad=3.0)
        ax.legend(
            loc="lower center",
            bbox_to_anchor=(0.5, 1.0),
            frameon=False,
            borderaxespad=0.0,
        )
        if i == 2:
            ax.set_xlabel("Time")

    fig.subplots_adjust(left=0.135, right=0.965, top=0.935, bottom=0.063, hspace=0.388)
    fig.savefig("render.png", dpi=120, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
