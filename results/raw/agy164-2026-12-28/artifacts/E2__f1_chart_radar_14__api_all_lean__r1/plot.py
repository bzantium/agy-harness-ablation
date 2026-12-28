import numpy as np
import matplotlib.pyplot as plt


def main():
    categories = [
        "Roleplay",
        "Writing",
        "Humanities",
        "STEM",
        "Extraction",
        "Coding",
        "Math",
        "Reasoning",
    ]
    n_cats = len(categories)
    angles = np.linspace(0, 2 * np.pi, n_cats, endpoint=False).tolist()
    angles += angles[:1]

    models = [
        ("GPT-J-6B", [0.70, 0.90, 0.80, 0.85, 0.80, 0.75, 0.90, 0.85], "#5471ab"),
        ("TinyLLaMA-1.1B", [0.50, 0.65, 0.60, 0.70, 0.65, 0.60, 0.75, 0.70], "#d1885c"),
        ("OpenLLaMA-3B", [0.60, 0.80, 0.70, 0.75, 0.70, 0.65, 0.80, 0.75], "#6aa66e"),
        ("OpenMoE-8B/32E", [0.85, 0.95, 0.90, 0.95, 0.90, 0.80, 0.95, 0.90], "#b65655"),
    ]

    fig, ax = plt.subplots(figsize=(6.5, 5.445), dpi=100, subplot_kw=dict(polar=True))

    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, fontsize=12)
    ax.tick_params(axis="x", pad=14.5)

    ax.set_ylim(0, 1.0)
    ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_yticklabels([])

    for name, values, color in models:
        vals = values + values[:1]
        ax.plot(
            angles,
            vals,
            marker="o",
            linewidth=2.5,
            markersize=7.0,
            color=color,
            label=name,
        )

    ax.legend(
        loc="upper left",
        bbox_to_anchor=(1.0, 1.0),
        fontsize=12,
        labelspacing=0.38,
        borderaxespad=0.4,
    )

    fig.savefig("render.png", dpi=100, bbox_inches="tight", pad_inches=0.115)
    plt.close(fig)


if __name__ == "__main__":
    main()
