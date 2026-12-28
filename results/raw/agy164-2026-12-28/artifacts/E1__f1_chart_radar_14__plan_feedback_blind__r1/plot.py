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

    series = [
        ("GPT-J-6B", [0.70, 0.90, 0.80, 0.85, 0.80, 0.75, 0.90, 0.85], "#5471ab"),
        ("TinyLLaMA-1.1B", [0.50, 0.65, 0.60, 0.70, 0.65, 0.60, 0.75, 0.70], "#d1885c"),
        ("OpenLLaMA-3B", [0.60, 0.80, 0.70, 0.75, 0.70, 0.65, 0.80, 0.75], "#6aa66e"),
        ("OpenMoE-8B/32E", [0.85, 0.95, 0.90, 0.95, 0.90, 0.80, 0.95, 0.90], "#b65655"),
    ]

    num_vars = len(categories)
    angles = np.linspace(0, 2 * np.pi, num_vars, endpoint=False).tolist()
    angles_closed = angles + angles[:1]

    fig, ax = plt.subplots(figsize=(6.0, 5.44), dpi=100, subplot_kw=dict(polar=True))

    # Start from top (North) and go clockwise
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)

    # Category labels on spokes
    ax.set_xticks(angles)
    ax.set_xticklabels(categories, fontsize=12)
    ax.tick_params(axis="x", pad=15)

    # Concentric grid circles at 0.2, 0.4, 0.6, 0.8 (no radial labels)
    ax.set_ylim(0, 1.0)
    ax.set_yticks([0.2, 0.4, 0.6, 0.8])
    ax.set_yticklabels([])
    ax.grid(True, color="#b0b0b0", linewidth=0.8)

    # Plot each model
    for label, values, color in series:
        vals_closed = values + values[:1]
        ax.plot(
            angles_closed,
            vals_closed,
            marker="o",
            linewidth=2.5,
            markersize=7.5,
            color=color,
            label=label,
        )

    ax.legend(
        loc="upper left",
        bbox_to_anchor=(1.0, 1.003),
        fontsize=12,
        frameon=True,
        labelspacing=0.38,
        borderpad=0.36,
        borderaxespad=0.50,
    )

    fig.savefig("render.png", dpi=100, bbox_inches="tight", pad_inches=0.11)
    plt.close(fig)


if __name__ == "__main__":
    main()
