import numpy as np
import matplotlib
matplotlib.use("Agg")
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
    n_cats = len(categories)
    angles = np.linspace(0, 2 * np.pi, n_cats, endpoint=False).tolist()
    angles += angles[:1]

    series = [
        ("GPT-J-6B",       [0.80, 0.90, 0.70, 0.85, 0.90, 0.75, 0.80, 0.85], "#5471ab"),
        ("TinyLLaMA-1.1B", [0.60, 0.65, 0.50, 0.70, 0.75, 0.60, 0.65, 0.70], "#d1885c"),
        ("OpenLLaMA-3B",   [0.70, 0.80, 0.60, 0.75, 0.80, 0.65, 0.70, 0.75], "#6aa66e"),
        ("OpenMoE-8B/32E", [0.90, 0.95, 0.85, 0.90, 0.95, 0.80, 0.90, 0.95], "#b65655"),
    ]

    width_px, height_px = 712, 528
    dpi = 120
    fig = plt.figure(figsize=(width_px / dpi, height_px / dpi), dpi=dpi, facecolor="white")

    # Polar axes placement matching target geometry (cx=276.63, cy_from_bottom=264.14, R=209.61 px)
    cx_fig = 276.634
    cy_fig = height_px - 263.861
    radius = 209.610
    ax = fig.add_axes(
        [
            (cx_fig - radius) / width_px,
            (cy_fig - radius) / height_px,
            (2 * radius) / width_px,
            (2 * radius) / height_px,
        ],
        polar=True,
    )

    for label, values, color in series:
        closed_values = values + values[:1]
        ax.plot(
            angles,
            closed_values,
            marker="o",
            linewidth=2.1,
            markersize=6.0,
            color=color,
            label=label,
        )

    ax.set_ylim(0.0, 1.0)
    ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_yticklabels([])

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, fontsize=10)
    ax.tick_params(axis="x", pad=10.2)

    ax.spines["polar"].set_linewidth(0.8)
    ax.grid(True, linewidth=0.9, color="#b0b0b0")

    ax.legend(
        loc="upper left",
        bbox_to_anchor=(1, 1),
        fontsize=10,
        frameon=True,
        framealpha=0.8,
        edgecolor="0.8",
        labelspacing=0.37,
        borderpad=0.35,
    )

    fig.savefig("render.png", dpi=dpi, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
