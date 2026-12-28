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

    data = {
        "GPT-J-6B":       [7.0, 9.0, 8.0, 8.5, 8.0, 7.5, 9.0, 8.5],
        "TinyLLaMA-1.1B": [5.0, 6.5, 6.0, 7.0, 6.5, 6.0, 7.5, 7.0],
        "OpenLLaMA-3B":   [6.0, 8.0, 7.0, 7.5, 7.0, 6.5, 8.0, 7.5],
        "OpenMoE-8B/32E": [8.5, 9.5, 9.0, 9.5, 9.0, 8.0, 9.5, 9.0],
    }

    colors = {
        "GPT-J-6B":       "#5471ab",
        "TinyLLaMA-1.1B": "#d1885c",
        "OpenLLaMA-3B":   "#6aa66e",
        "OpenMoE-8B/32E": "#b65655",
    }

    n = len(categories)
    angles = np.linspace(0, 2 * np.pi, n, endpoint=False)
    angles_closed = np.concatenate([angles, [angles[0]]])

    fig, ax = plt.subplots(figsize=(6.0, 5.44), dpi=100, subplot_kw={"polar": True})

    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)

    ax.set_xticks(angles)
    ax.set_xticklabels(categories, fontsize=12)
    ax.tick_params(axis="x", pad=14.5)

    ax.set_ylim(0, 10)
    ax.set_yticks([2, 4, 6, 8, 10])
    ax.set_yticklabels([])

    ax.grid(True, color="#b0b0b0", linewidth=0.9)
    ax.spines["polar"].set_linewidth(1.0)
    ax.spines["polar"].set_color("black")

    for model, values in data.items():
        vals_closed = np.concatenate([values, [values[0]]])
        ax.plot(
            angles_closed,
            vals_closed,
            marker="o",
            linewidth=2.3,
            markersize=7.2,
            color=colors[model],
            label=model,
        )

    ax.legend(
        loc="upper left",
        bbox_to_anchor=(1.006, 1.005),
        fontsize=12,
        frameon=True,
        labelspacing=0.38,
        borderpad=0.4,
        borderaxespad=0.5,
        handlelength=2.0,
        handletextpad=0.75,
    )

    fig.savefig("render.png", dpi=100, bbox_inches="tight", pad_inches=0.11)
    plt.close(fig)


if __name__ == "__main__":
    main()
