import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Model labels
y_labels = ["ada", "mistral", "distilroberta", "mpnet", "MiniLM", "qa-distilbert"]
x_labels = ["ada", "mis", "dis", "mpn", "Min", "qad"]

# Upper triangle: Bottleneck Distance (Greens, vmin=0.02020, vmax=0.96390)
bottleneck = np.full((6, 6), np.nan)
bottleneck[0, 1] = 0.71594
bottleneck[0, 2] = 0.60492
bottleneck[0, 3] = 0.54941
bottleneck[0, 4] = 0.42358
bottleneck[0, 5] = 0.64933
bottleneck[1, 2] = 0.96390
bottleneck[1, 3] = 0.38287
bottleneck[1, 4] = 0.79366
bottleneck[1, 5] = 0.53461
bottleneck[2, 3] = 0.08681
bottleneck[2, 4] = 0.02020
bottleneck[2, 5] = 0.83437
bottleneck[3, 4] = 0.46429
bottleneck[3, 5] = 0.78256
bottleneck[4, 5] = 0.41988

# Lower triangle: Wasserstein Distance (Blues, vmin=0.01819, vmax=0.97959)
wasserstein = np.full((6, 6), np.nan)
wasserstein[1, 0] = 0.43668
wasserstein[2, 0] = 0.57241
wasserstein[2, 1] = 0.92681
wasserstein[3, 0] = 0.78354
wasserstein[3, 1] = 0.87403
wasserstein[3, 2] = 0.97959
wasserstein[4, 0] = 0.11998
wasserstein[4, 1] = 0.64027
wasserstein[4, 2] = 0.14261
wasserstein[4, 3] = 0.94566
wasserstein[5, 0] = 0.26325
wasserstein[5, 1] = 0.77600
wasserstein[5, 2] = 0.45553
wasserstein[5, 3] = 0.57241
wasserstein[5, 4] = 0.01819

# Exact figure dimensions matching target.png (958 x 624 at 120 dpi)
W, H = 958.0, 624.0
dpi = 120
fig = plt.figure(figsize=(W / dpi, H / dpi), dpi=dpi, facecolor="white")

# Exact axes coordinates in figure-normalized units (bottom-left origin)
# Heatmap: x=[124.5, 687.5], y_img=[20.0, 583.5] -> y_fig=[624-583.5, 624-20.0]
ax = fig.add_axes([124.5 / W, (H - 583.5) / H, (687.5 - 124.5) / W, (583.5 - 20.0) / H])
# Green colorbar (Bottleneck Distance): x=[704.5, 733.5], y_img=[14.5, 588.0]
cax_green = fig.add_axes([704.5 / W, (H - 588.0) / H, 29.0 / W, (588.0 - 14.5) / H])
# Blue colorbar (Wasserstein Distance): x=[837.5, 866.5], y_img=[11.5, 591.0]
cax_blue = fig.add_axes([837.5 / W, (H - 591.0) / H, 29.0 / W, (591.0 - 11.5) / H])

# Plot lower triangle (Wasserstein Distance, Blues)
sns.heatmap(
    wasserstein,
    mask=np.isnan(wasserstein),
    cmap="Blues",
    ax=ax,
    cbar=True,
    cbar_ax=cax_blue,
    cbar_kws={"label": "Wasserstein Distance", "format": "%.2f"},
    xticklabels=x_labels,
    yticklabels=y_labels,
)

# Plot upper triangle (Bottleneck Distance, Greens)
sns.heatmap(
    bottleneck,
    mask=np.isnan(bottleneck),
    cmap="Greens",
    ax=ax,
    cbar=True,
    cbar_ax=cax_green,
    cbar_kws={"label": "Bottleneck Distance", "format": "%.2f"},
    xticklabels=x_labels,
    yticklabels=y_labels,
)

# Ensure horizontal tick labels and exact tick styling
ax.set_xticklabels(x_labels, rotation=0)
ax.set_yticklabels(y_labels, rotation=0)
ax.tick_params(axis="x", length=3.0, width=0.8, pad=3.5)
ax.tick_params(axis="y", length=3.0, width=0.8, pad=4.2)

# Colorbar outline, ticks, and label padding
for cax, label in ((cax_green, "Bottleneck Distance"), (cax_blue, "Wasserstein Distance")):
    for spine in cax.spines.values():
        spine.set_visible(True)
        spine.set_edgecolor("black")
        spine.set_linewidth(0.8)
    cax.set_yticks(np.arange(0.1, 0.95, 0.1))
    cax.tick_params(axis="y", length=3.0, width=0.8, pad=4.2)
    cax.set_ylabel(label, labelpad=8.5)

fig.savefig("render.png", dpi=dpi, facecolor="white")
plt.close(fig)
