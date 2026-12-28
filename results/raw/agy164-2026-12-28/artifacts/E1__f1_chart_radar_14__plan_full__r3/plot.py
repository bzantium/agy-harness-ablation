import matplotlib.pyplot as plt
import numpy as np

# Categories in clockwise order starting from the top (12 o'clock)
categories = [
    'Roleplay',
    'Writing',
    'Humanities',
    'STEM',
    'Extraction',
    'Coding',
    'Math',
    'Reasoning',
]

# Data values on a 0-10 scale (radial gridlines at 2, 4, 6, 8, outer border at 10)
models = [
    ('GPT-J-6B',       [7.0, 9.0, 8.0, 8.5, 8.0, 7.5, 9.0, 8.5], '#5471ab'),
    ('TinyLLaMA-1.1B', [5.0, 6.5, 6.0, 7.0, 6.5, 6.0, 7.5, 7.0], '#d1885c'),
    ('OpenLLaMA-3B',   [6.0, 8.0, 7.0, 7.5, 7.0, 6.5, 8.0, 7.5], '#6aa66e'),
    ('OpenMoE-8B/32E', [8.5, 9.5, 9.0, 9.5, 9.0, 8.0, 9.5, 9.0], '#b65655'),
]

angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
angles += angles[:1]

fig, ax = plt.subplots(figsize=(6.4, 4.8), dpi=113.5, subplot_kw=dict(polar=True))

# Start at top (pi/2) and go clockwise (-1)
ax.set_theta_offset(np.pi / 2)
ax.set_theta_direction(-1)

for label, values, color in models:
    closed_values = values + values[:1]
    ax.plot(
        angles,
        closed_values,
        marker='o',
        linestyle='-',
        label=label,
        color=color,
        linewidth=2.2,
        markersize=6.3,
    )

# Configure angular ticks and labels
ax.set_xticks(angles[:-1])
ax.set_xticklabels(categories, fontsize=10.6)
ax.tick_params(axis='x', pad=11.3)

# Configure radial limits and gridlines (no radial tick labels)
ax.set_ylim(0, 10)
ax.set_yticks([2, 4, 6, 8])
ax.set_yticklabels([])

# Place legend outside to the upper right
ax.legend(
    loc='upper left',
    bbox_to_anchor=(1.0, 1.0),
    fontsize=10.6,
    labelspacing=0.36,
    borderpad=0.35,
)

fig.savefig('render.png', dpi=113.5, bbox_inches='tight')
plt.close(fig)
