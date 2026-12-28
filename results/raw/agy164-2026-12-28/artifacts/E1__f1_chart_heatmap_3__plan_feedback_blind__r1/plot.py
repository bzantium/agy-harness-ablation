import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Embedding model labels (full names on y-axis, abbreviated names on x-axis)
y_labels = ["ada", "mistral", "distilroberta", "mpnet", "MiniLM", "qa-distilbert"]
x_labels = ["ada", "mis", "dis", "mpn", "Min", "qad"]

# Upper triangle: Bottleneck Distance (Greens colormap)
bottleneck = np.array([
    [np.nan, 0.7149, 0.6044, 0.5454, 0.4238, 0.6449],
    [np.nan, np.nan, 0.9636, 0.3833, 0.7923, 0.5307],
    [np.nan, np.nan, np.nan, 0.0886, 0.0204, 0.8328],
    [np.nan, np.nan, np.nan, np.nan, 0.4607, 0.7812],
    [np.nan, np.nan, np.nan, np.nan, np.nan, 0.4165],
    [np.nan, np.nan, np.nan, np.nan, np.nan, np.nan],
])

# Lower triangle: Wasserstein Distance (Blues colormap)
wasserstein = np.array([
    [np.nan, np.nan, np.nan, np.nan, np.nan, np.nan],
    [0.4370, np.nan, np.nan, np.nan, np.nan, np.nan],
    [0.5682, 0.9244, np.nan, np.nan, np.nan, np.nan],
    [0.7782, 0.8719, 0.9788, np.nan, np.nan, np.nan],
    [0.1183, 0.6395, 0.1445, 0.9432, np.nan, np.nan],
    [0.2645, 0.7744, 0.4557, 0.5682, 0.0189, np.nan],
])

# Figure geometry matching target.png (958 x 624 px at 121 dpi)
W_PX, H_PX = 958, 624
DPI = 121

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10.0,
    "axes.linewidth": 0.8,
})

fig = plt.figure(figsize=(W_PX / DPI, H_PX / DPI), dpi=DPI, facecolor="white")

# Main square heatmap axes and two colorbar axes
ax = fig.add_axes([124.5 / W_PX, (H_PX - 583.0) / H_PX, 563.5 / W_PX, 563.5 / H_PX])
cax_green = fig.add_axes([705.5 / W_PX, (H_PX - 588.0) / H_PX, 28.5 / W_PX, 573.5 / H_PX])
cax_blue = fig.add_axes([838.0 / W_PX, (H_PX - 591.0) / H_PX, 29.0 / W_PX, 579.5 / H_PX])

cbar_ticks = np.arange(0.1, 1.0, 0.1)

# Plot lower triangle (Wasserstein Distance, Blues)
sns.heatmap(
    wasserstein,
    ax=ax,
    cmap="Blues",
    cbar=True,
    cbar_ax=cax_blue,
    cbar_kws={"ticks": cbar_ticks, "format": "%.2f"},
    xticklabels=x_labels,
    yticklabels=y_labels,
    square=True,
)

# Plot upper triangle (Bottleneck Distance, Greens)
sns.heatmap(
    bottleneck,
    ax=ax,
    cmap="Greens",
    cbar=True,
    cbar_ax=cax_green,
    cbar_kws={"ticks": cbar_ticks, "format": "%.2f"},
    xticklabels=x_labels,
    yticklabels=y_labels,
    square=True,
)

# Format heatmap ticks and spines
ax.set_facecolor("white")
ax.tick_params(axis="y", rotation=0, length=3.0, pad=4.0)
ax.tick_params(axis="x", rotation=0, length=3.0, pad=3.5)
for spine in ax.spines.values():
    spine.set_visible(False)

# Format colorbar outlines, ticks, and labels
for cax, label in [(cax_green, "Bottleneck Distance"), (cax_blue, "Wasserstein Distance")]:
    cax.set_ylabel(label, labelpad=8.5)
    cax.tick_params(length=3.0, pad=4.0)
    for spine in cax.spines.values():
        spine.set_visible(True)
        spine.set_edgecolor("black")
        spine.set_linewidth(0.8)

fig.savefig("render.png", dpi=DPI)
plt.close(fig)
