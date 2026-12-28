import numpy as np
import matplotlib.pyplot as plt


def main():
    x = np.arange(11)

    y_growth = np.array([
        1.178, 0.758, 0.608, 0.589, 0.449,
        0.091, 0.230, 0.080, 0.058, 0.090, 0.047,
    ])
    y_decay = np.array([
        1.074, 0.411, 0.136, 0.068, 0.028,
        0.076, -0.015, 0.018, -0.041, -0.132, 0.027,
    ])
    y_osc = np.array([
        0.086, 0.766, 1.138, 0.000, -0.759,
        -0.986, -0.140, 0.795, 0.998, 0.448, -0.635,
    ])

    fig, axes = plt.subplots(3, 1, figsize=(6, 9), dpi=120)

    configs = [
        (
            axes[0],
            y_growth,
            "green",
            "o",
            "Growth",
            "Exponential Growth Over Time",
            (-0.2, 1.3),
            [-0.2, 0.3, 0.8, 1.3],
            False,
        ),
        (
            axes[1],
            y_decay,
            "red",
            "x",
            "Decay",
            "Exponential Decay Over Time",
            (-0.2, 1.3),
            [-0.2, 0.3, 0.8, 1.3],
            False,
        ),
        (
            axes[2],
            y_osc,
            "blue",
            "s",
            "Oscillation",
            "Oscillatory Behavior Over Time",
            (-1.2, 1.2),
            [-1.2, -1.0, 0.0, 1.0, 1.2],
            True,
        ),
    ]

    for ax, y, color, marker, label, title, ylim, yticks, show_xlabel in configs:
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
        )
        ax.set_title(title, pad=22)
        ax.set_ylabel("Value")
        if show_xlabel:
            ax.set_xlabel("Time")
        ax.set_xlim(0, 10)
        ax.set_xticks([0, 2, 4, 6, 8, 10])
        ax.set_ylim(*ylim)
        ax.set_yticks(yticks)
        ax.grid(True, linestyle="--", alpha=0.5)
        ax.legend(
            loc="upper center",
            bbox_to_anchor=(0.5, 1.16),
            frameon=False,
        )

    plt.tight_layout()
    plt.savefig("render.png", dpi=120, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
