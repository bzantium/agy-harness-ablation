import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main():
    plt.rcParams["text.hinting"] = "default"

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
    n_cats = len(categories)
    angles = np.linspace(0, 2 * np.pi, n_cats, endpoint=False).tolist()
    angles_closed = angles + angles[:1]

    models = [
        ("GPT-J-6B", "#5471ab", [8.0, 9.0, 7.0, 8.5, 9.0, 7.5, 8.0, 8.5]),
        ("TinyLLaMA-1.1B", "#d1885c", [6.0, 6.5, 5.0, 7.0, 7.5, 6.0, 6.5, 7.0]),
        ("OpenLLaMA-3B", "#6aa66e", [7.0, 8.0, 6.0, 7.5, 8.0, 6.5, 7.0, 7.5]),
        ("OpenMoE-8B/32E", "#b65655", [9.0, 9.5, 8.5, 9.0, 9.5, 8.0, 9.0, 9.5]),
    ]

    fig, ax = plt.subplots(
        figsize=(5.446, 5.446),
        dpi=100,
        subplot_kw={"polar": True},
    )

    for label, color, values in models:
        ax.plot(
            angles_closed,
            values + values[:1],
            marker="o",
            linewidth=2.5,
            markersize=7.2,
            color=color,
            label=label,
        )

    ax.set_ylim(0, 10)
    ax.set_yticks([2, 4, 6, 8, 10])
    ax.set_yticklabels([])

    ax.set_xticks(angles)
    ax.set_xticklabels(categories, fontsize=12)
    ax.tick_params(axis="x", pad=13.8)

    ax.legend(
        loc="upper left",
        bbox_to_anchor=(1.0, 1.0),
        fontsize=12,
        labelspacing=0.42,
        handletextpad=0.85,
    )

    fig.savefig("render.png", dpi=100, bbox_inches="tight", pad_inches=0.122)
    plt.close(fig)


if __name__ == "__main__":
    main()
