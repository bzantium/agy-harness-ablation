import matplotlib.pyplot as plt
import numpy as np


def main():
    np.random.seed(0)
    x = np.linspace(0, 10, 11)
    y_growth = np.exp(-x / 3) + np.random.normal(0, 0.1, len(x))
    y_decay = np.exp(-x) + np.random.normal(0, 0.05, len(x))
    y_oscillation = np.sin(x) + np.random.normal(0, 0.1, len(x))

    fig, axes = plt.subplots(3, 1, figsize=(6, 9), dpi=120)

    configs = [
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
            y_oscillation,
            "blue",
            "s",
            "Oscillation",
            "Oscillatory Behavior Over Time",
            (-1.2, 1.2),
            [-1.2, -1.0, 0.0, 1.0, 1.2],
        ),
    ]

    for ax, (y, color, marker, label, title, ylim, yticks) in zip(axes, configs):
        ax.plot(
            x,
            y,
            color=color,
            marker=marker,
            linewidth=1.5,
            markersize=6,
            label=label,
            clip_on=False,
        )
        ax.set_title(title, pad=21.5)
        ax.set_ylabel("Value", labelpad=3.8)
        ax.set_xlim(0, 10)
        ax.set_xticks([0, 2, 4, 6, 8, 10])
        ax.set_ylim(*ylim)
        ax.set_yticks(yticks)
        ax.grid(True, linestyle="--", alpha=0.5)
        ax.tick_params(color="gray", length=3.0, pad=3.0)
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.16), frameon=False)

    axes[2].set_xlabel("Time", labelpad=3.2)

    plt.tight_layout()
    plt.savefig("render.png", dpi=120, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
