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

    series = [
        ("GPT-J-6B",       [0.80, 0.90, 0.70, 0.85, 0.90, 0.75, 0.80, 0.85], "#5471ab"),
        ("TinyLLaMA-1.1B", [0.60, 0.65, 0.50, 0.70, 0.75, 0.60, 0.65, 0.70], "#d1885c"),
        ("OpenLLaMA-3B",   [0.70, 0.80, 0.60, 0.75, 0.80, 0.65, 0.70, 0.75], "#6aa66e"),
        ("OpenMoE-8B/32E", [0.90, 0.95, 0.85, 0.90, 0.95, 0.80, 0.90, 0.95], "#b65655"),
    ]

    plt.rcParams["font.family"] = "DejaVu Sans"
    plt.rcParams["axes.linewidth"] = 0.8
    plt.rcParams["grid.linewidth"] = 0.65
    plt.rcParams["grid.color"] = "#b0b0b0"

    dpi = 120
    width_px, height_px = 712, 528
    cx_px, cy_px, r_px = 276.653, 263.864, 209.661

    left = (cx_px - r_px) / width_px
    bottom = (height_px - (cy_px + r_px)) / height_px
    ax_w = (2.0 * r_px) / width_px
    ax_h = (2.0 * r_px) / height_px

    fig = plt.figure(figsize=(width_px / dpi, height_px / dpi), dpi=dpi, facecolor="white")
    ax = fig.add_axes([left, bottom, ax_w, ax_h], polar=True)
    ax.set_facecolor("white")

    angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
    angles_closed = angles + [angles[0]]

    for label, values, color in series:
        values_closed = values + [values[0]]
        ax.plot(
            angles_closed,
            values_closed,
            marker="o",
            linewidth=2.1,
            markersize=6.0,
            color=color,
            label=label,
        )

    ax.set_ylim(0.0, 1.0)
    ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_yticklabels([])

    ax.set_xticks(angles)
    ax.set_xticklabels(categories, fontsize=10.0)
    ax.tick_params(axis="x", pad=10.0)
    ax.grid(True)

    ax.legend(
        loc="upper left",
        bbox_to_anchor=(1.0, 1.0),
        fontsize=10.0,
        frameon=True,
        fancybox=True,
        framealpha=0.8,
        edgecolor="0.8",
        facecolor="white",
        labelspacing=0.36,
        borderpad=0.38,
        handlelength=2.0,
        handletextpad=0.85,
        borderaxespad=0.5,
    )

    fig.savefig("render.png", dpi=dpi, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
