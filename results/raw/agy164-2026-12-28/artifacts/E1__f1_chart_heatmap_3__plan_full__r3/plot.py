import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np

# Model labels
y_labels = ["ada", "mistral", "distilroberta", "mpnet", "MiniLM", "qa-distilbert"]
x_labels = ["ada", "mis", "dis", "mpn", "Min", "qad"]

# Upper triangle: Bottleneck Distance (Greens, range [0.0204, 0.9636])
bottleneck = np.full((6, 6), np.nan)
bottleneck[0, 1] = 0.7149
bottleneck[0, 2] = 0.6043
bottleneck[0, 3] = 0.5454
bottleneck[0, 4] = 0.4238
bottleneck[0, 5] = 0.6449
bottleneck[1, 2] = 0.9636
bottleneck[1, 3] = 0.3833
bottleneck[1, 4] = 0.7922
bottleneck[1, 5] = 0.5307
bottleneck[2, 3] = 0.0886
bottleneck[2, 4] = 0.0204
bottleneck[2, 5] = 0.8328
bottleneck[3, 4] = 0.4606
bottleneck[3, 5] = 0.7812
bottleneck[4, 5] = 0.4164

# Lower triangle: Wasserstein Distance (Blues, range [0.0189, 0.9788])
wasserstein = np.full((6, 6), np.nan)
wasserstein[1, 0] = 0.4370
wasserstein[2, 0] = 0.5682
wasserstein[2, 1] = 0.9244
wasserstein[3, 0] = 0.7782
wasserstein[3, 1] = 0.8719
wasserstein[3, 2] = 0.9788
wasserstein[4, 0] = 0.1183
wasserstein[4, 1] = 0.6395
wasserstein[4, 2] = 0.1408
wasserstein[4, 3] = 0.9432
wasserstein[5, 0] = 0.2645
wasserstein[5, 1] = 0.7745
wasserstein[5, 2] = 0.4557
wasserstein[5, 3] = 0.5682
wasserstein[5, 4] = 0.0189

# Exact figure dimensions matching target (958 x 624 at 120 dpi -> ~10 pt default font)
dpi = 120
fig_w, fig_h = 958 / dpi, 624 / dpi

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10.1,
    "axes.linewidth": 0.85,
    "xtick.major.size": 3.2,
    "ytick.major.size": 3.2,
    "xtick.major.pad": 3.5,
    "ytick.major.pad": 4.6,
})

fig = plt.figure(figsize=(fig_w, fig_h), dpi=dpi, facecolor="white")

# Main heatmap axes (square grid)
ax = fig.add_axes([125 / 958, 41 / 624, 562 / 958, 563 / 624])
ax.set_facecolor("white")

# Colorbar axes positioned to match target geometry
cax_green = fig.add_axes([705.5 / 958, 36 / 624, 28.5 / 958, 573.5 / 624])
cax_blue = fig.add_axes([838 / 958, 33 / 624, 29 / 958, 579.5 / 624])

# Plot upper and lower triangles
im_green = ax.imshow(
    bottleneck,
    cmap="Greens",
    vmin=0.0204,
    vmax=0.9636,
    interpolation="nearest",
    aspect="auto",
)
im_blue = ax.imshow(
    wasserstein,
    cmap="Blues",
    vmin=0.0189,
    vmax=0.9788,
    interpolation="nearest",
    aspect="auto",
)

# Configure heatmap ticks and remove spines
ax.set_xticks(np.arange(6))
ax.set_yticks(np.arange(6))
ax.set_xticklabels(x_labels)
ax.set_yticklabels(y_labels)
ax.tick_params(top=False, right=False, direction="out")
for spine in ax.spines.values():
    spine.set_visible(False)

# Configure colorbars
cb_ticks = np.arange(0.10, 0.95, 0.10)

cbar_green = fig.colorbar(im_green, cax=cax_green, ticks=cb_ticks)
cbar_green.ax.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.2f"))
cbar_green.set_label("Bottleneck Distance", labelpad=8)
cbar_green.ax.tick_params(direction="out", length=3.2, pad=4.0)

cbar_blue = fig.colorbar(im_blue, cax=cax_blue, ticks=cb_ticks)
cbar_blue.ax.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.2f"))
cbar_blue.set_label("Wasserstein Distance", labelpad=8)
cbar_blue.ax.tick_params(direction="out", length=3.2, pad=4.0)

fig.savefig("render.png", dpi=dpi, facecolor="white")
plt.close(fig)
