import matplotlib.pyplot as plt
import numpy as np

# Categories clockwise starting from top (90 degrees)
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

# Model scores on a [0, 1] scale (concentric grid circles at 0.2, 0.4, 0.6, 0.8, 1.0)
models = [
    ("GPT-J-6B", "#5471ab", [0.70, 0.90, 0.80, 0.85, 0.80, 0.75, 0.90, 0.85]),
    ("TinyLLaMA-1.1B", "#d1885c", [0.50, 0.65, 0.60, 0.70, 0.65, 0.60, 0.75, 0.70]),
    ("OpenLLaMA-3B", "#6aa66e", [0.60, 0.80, 0.70, 0.75, 0.70, 0.65, 0.80, 0.75]),
    ("OpenMoE-8B/32E", "#b65655", [0.85, 0.95, 0.90, 0.95, 0.90, 0.80, 0.95, 0.90]),
]

num_vars = len(categories)
angles = np.linspace(0, 2 * np.pi, num_vars, endpoint=False)
angles_closed = np.concatenate([angles, [angles[0]]])

fig, ax = plt.subplots(figsize=(6.0, 5.45), dpi=100, subplot_kw={"polar": True})

# Start at top and go clockwise
ax.set_theta_offset(np.pi / 2)
ax.set_theta_direction(-1)

# Category spoke labels
ax.set_xticks(angles)
ax.set_xticklabels(categories, fontsize=12)
ax.tick_params(axis="x", pad=14.5)

# Concentric radial gridlines without numeric labels
ax.set_ylim(0.0, 1.0)
ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
ax.set_yticklabels([])
ax.grid(True, color="#b0b0b0", linewidth=0.8)
ax.set_axisbelow(True)

# Plot each model series
for label, color, values in models:
    values_closed = values + [values[0]]
    ax.plot(
        angles_closed,
        values_closed,
        marker="o",
        linestyle="-",
        color=color,
        linewidth=2.5,
        markersize=7.2,
        label=label,
    )

# Legend positioned at upper right outside the polar circle
ax.legend(
    loc="upper left",
    bbox_to_anchor=(1.0, 1.0),
    fontsize=12,
    frameon=True,
    fancybox=True,
    framealpha=0.8,
    edgecolor="0.8",
    labelspacing=0.39,
    borderpad=0.38,
)

fig.savefig("render.png", dpi=100, bbox_inches="tight", pad_inches=0.105)
plt.close(fig)
