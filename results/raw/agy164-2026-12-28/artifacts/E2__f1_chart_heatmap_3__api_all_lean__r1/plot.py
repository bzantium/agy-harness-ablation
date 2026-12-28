import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Model labels
y_labels = ["ada", "mistral", "distilroberta", "mpnet", "MiniLM", "qa-distilbert"]
x_labels = ["ada", "mis", "dis", "mpn", "Min", "qad"]

# Upper triangle: Bottleneck Distance (Greens colormap)
# Range determined from colorbar ticks: vmin=0.02209, vmax=0.96275
g_vmin, g_vmax = 0.02209, 0.96275
bottleneck = np.full((6, 6), np.nan)
for (r, c), idx in [
    ((0, 1), 188), ((0, 2), 158), ((0, 3), 143), ((0, 4), 109), ((0, 5), 170),
    ((1, 2), 255), ((1, 3), 98),  ((1, 4), 209), ((1, 5), 139),
    ((2, 3), 18),  ((2, 4), 0),   ((2, 5), 220),
    ((3, 4), 120), ((3, 5), 206),
    ((4, 5), 108),
]:
    bottleneck[r, c] = g_vmin + (idx / 255.0) * (g_vmax - g_vmin)

# Lower triangle: Wasserstein Distance (Blues colormap)
# Range determined from colorbar ticks: vmin=0.02059, vmax=0.97877
b_vmin, b_vmax = 0.02059, 0.97877
wasserstein = np.full((6, 6), np.nan)
for (r, c), idx in [
    ((1, 0), 111),
    ((2, 0), 147), ((2, 1), 241),
    ((3, 0), 203), ((3, 1), 227), ((3, 2), 255),
    ((4, 0), 27),  ((4, 1), 165), ((4, 2), 33),  ((4, 3), 246),
    ((5, 0), 65),  ((5, 1), 201), ((5, 2), 116), ((5, 3), 147), ((5, 4), 0),
]:
    wasserstein[r, c] = b_vmin + (idx / 255.0) * (b_vmax - b_vmin)

# Match target image dimensions (958 x 624 px) and typography scale (120 dpi at 10pt)
W_PX, H_PX = 958, 624
DPI = 120.0

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.linewidth": 0.8,
})

fig = plt.figure(figsize=(W_PX / DPI, H_PX / DPI), dpi=DPI, facecolor="white")

# Axes positions in normalized figure coordinates matching target layout
ax = fig.add_axes([124.5 / W_PX, (H_PX - 583.5) / H_PX, 563.0 / W_PX, 563.5 / H_PX])
cax_green = fig.add_axes([705.5 / W_PX, (H_PX - 588.5) / H_PX, 29.0 / W_PX, 574.0 / H_PX])
cax_blue = fig.add_axes([838.5 / W_PX, (H_PX - 591.5) / H_PX, 29.0 / W_PX, 580.0 / H_PX])

# Masks for lower and upper triangles (keeping diagonal white)
mask_upper = np.triu(np.ones((6, 6), dtype=bool))
mask_lower = np.tril(np.ones((6, 6), dtype=bool))

# Plot lower triangle (Wasserstein Distance - Blues)
sns.heatmap(
    wasserstein,
    mask=mask_upper,
    cmap="Blues",
    vmin=b_vmin,
    vmax=b_vmax,
    ax=ax,
    cbar=True,
    cbar_ax=cax_blue,
    cbar_kws={"label": "Wasserstein Distance", "format": "%.2f"},
    xticklabels=x_labels,
    yticklabels=y_labels,
)

# Plot upper triangle (Bottleneck Distance - Greens)
sns.heatmap(
    bottleneck,
    mask=mask_lower,
    cmap="Greens",
    vmin=g_vmin,
    vmax=g_vmax,
    ax=ax,
    cbar=True,
    cbar_ax=cax_green,
    cbar_kws={"label": "Bottleneck Distance", "format": "%.2f"},
    xticklabels=x_labels,
    yticklabels=y_labels,
)

# Ensure horizontal tick labels on both axes
ax.set_xticklabels(x_labels, rotation=0)
ax.set_yticklabels(y_labels, rotation=0)
ax.tick_params(axis="y", pad=4.0)
ax.tick_params(axis="x", pad=2.8)

# Set exact colorbar ticks
ticks = np.linspace(0.10, 0.90, 9)
for cax in (cax_green, cax_blue):
    cax.set_yticks(ticks)
    cax.set_yticklabels([f"{t:.2f}" for t in ticks])
    cax.yaxis.labelpad = 8.5
    for spine in cax.spines.values():
        spine.set_visible(True)
        spine.set_edgecolor("black")
        spine.set_linewidth(0.8)

fig.savefig("render.png", dpi=DPI, facecolor="white")
plt.close(fig)
