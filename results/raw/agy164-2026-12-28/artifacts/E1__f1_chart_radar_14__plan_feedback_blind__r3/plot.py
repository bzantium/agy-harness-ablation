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

    scores = {
        "GPT-J-6B": [7.0, 9.0, 8.0, 8.5, 8.0, 7.5, 9.0, 8.5],
        "TinyLLaMA-1.1B": [5.0, 6.5, 6.0, 7.0, 6.5, 6.0, 7.5, 7.0],
        "OpenLLaMA-3B": [6.0, 8.0, 7.0, 7.5, 7.0, 6.5, 8.0, 7.5],
        "OpenMoE-8B/32E": [8.5, 9.5, 9.0, 9.5, 9.0, 8.0, 9.5, 9.0],
    }

    colors = {
        "GPT-J-6B": "#5471ab",
        "TinyLLaMA-1.1B": "#d1885c",
        "OpenLLaMA-3B": "#6aa66e",
        "OpenMoE-8B/32E": "#b65655",
    }

    n_cats = len(categories)
    angles = np.linspace(0, 2 * np.pi, n_cats, endpoint=False)
    angles_closed = np.concatenate([angles, [angles[0]]])

    fig, ax = plt.subplots(
        figsize=(4.534, 4.534),
        subplot_kw={"projection": "polar"},
        dpi=120,
    )

    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)

    for model_name, values in scores.items():
        values_closed = values + [values[0]]
        ax.plot(
            angles_closed,
            values_closed,
            marker="o",
            linestyle="-",
            color=colors[model_name],
            linewidth=2.1,
            markersize=6.5,
            label=model_name,
        )

    ax.set_xticks(angles)
    ax.set_xticklabels(categories, fontsize=10.1)
    ax.tick_params(axis="x", pad=9.8)

    ax.set_ylim(0, 10)
    ax.set_yticks([2, 4, 6, 8, 10])
    ax.set_yticklabels([])

    ax.grid(True, linewidth=0.85)
    ax.spines["polar"].set_linewidth(0.85)

    ax.legend(
        loc="upper left",
        bbox_to_anchor=(1.0, 1.0),
        fontsize=10.1,
        labelspacing=0.35,
        borderpad=0.40,
        borderaxespad=0.46,
        handletextpad=0.80,
    )

    fig.savefig("render.png", dpi=120, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
