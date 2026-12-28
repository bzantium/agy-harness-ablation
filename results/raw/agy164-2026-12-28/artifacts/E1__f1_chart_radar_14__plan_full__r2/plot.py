import numpy as np
import matplotlib.pyplot as plt


def main():
    categories = [
        "Humanities",
        "Writing",
        "Roleplay",
        "Reasoning",
        "Math",
        "Coding",
        "Extraction",
        "STEM",
    ]

    series = [
        ("GPT-J-6B", "#5471ab", [8.0, 9.0, 7.0, 8.5, 9.0, 7.5, 8.0, 8.5]),
        ("TinyLLaMA-1.1B", "#d1885c", [6.0, 6.5, 5.0, 7.0, 7.5, 6.0, 6.5, 7.0]),
        ("OpenLLaMA-3B", "#6aa66e", [7.0, 8.0, 6.0, 7.5, 8.0, 6.5, 7.0, 7.5]),
        ("OpenMoE-8B/32E", "#b65655", [9.0, 9.5, 8.5, 9.0, 9.5, 8.0, 9.0, 9.5]),
    ]

    angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False)
    angles_closed = np.concatenate([angles, [angles[0]]])

    fig, ax = plt.subplots(figsize=(6.5, 5.44), dpi=100, subplot_kw=dict(polar=True))

    for label, color, values in series:
        values_closed = values + [values[0]]
        ax.plot(
            angles_closed,
            values_closed,
            "-o",
            color=color,
            linewidth=2.5,
            markersize=7.0,
            label=label,
        )

    ax.set_xticks(angles)
    ax.set_xticklabels(categories, fontsize=12.2)
    ax.tick_params(axis="x", pad=15.0)

    ax.set_ylim(0, 10)
    ax.set_yticks([2, 4, 6, 8, 10])
    ax.set_yticklabels([])
    ax.grid(True)

    ax.legend(
        loc="upper left",
        bbox_to_anchor=(1.0, 1.005),
        fontsize=12.2,
        labelspacing=0.38,
    )

    fig.savefig("render.png", dpi=100, bbox_inches="tight", pad_inches=0.105)
    plt.close(fig)


if __name__ == "__main__":
    main()
