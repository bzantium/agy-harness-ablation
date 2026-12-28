import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import seaborn as sns


def main():
    dpi = 122
    fig_w, fig_h = 958 / dpi, 624 / dpi

    y_labels = ["ada", "mistral", "distilroberta", "mpnet", "MiniLM", "qa-distilbert"]
    x_labels = ["ada", "mis", "dis", "mpn", "Min", "qad"]

    # Bottleneck Distance (upper triangle, Greens colormap)
    g_vmin, g_vmax = 0.02044, 0.96439
    bottleneck = np.full((6, 6), np.nan)
    upper_lut = {
        (0, 1): 188,
        (0, 2): 158,
        (0, 3): 143,
        (0, 4): 109,
        (0, 5): 170,
        (1, 2): 255,
        (1, 3): 98,
        (1, 4): 209,
        (1, 5): 139,
        (2, 3): 18,
        (2, 4): 0,
        (2, 5): 220,
        (3, 4): 120,
        (3, 5): 206,
        (4, 5): 108,
    }
    for (r, c), idx in upper_lut.items():
        t = 0.0 if idx == 0 else (1.0 if idx == 255 else (idx + 0.5) / 256.0)
        bottleneck[r, c] = g_vmin + t * (g_vmax - g_vmin)

    # Wasserstein Distance (lower triangle, Blues colormap)
    b_vmin, b_vmax = 0.01893, 0.97959
    wasserstein = np.full((6, 6), np.nan)
    lower_lut = {
        (1, 0): 111,
        (2, 0): 147,
        (2, 1): 241,
        (3, 0): 203,
        (3, 1): 227,
        (3, 2): 255,
        (4, 0): 27,
        (4, 1): 165,
        (4, 2): 33,
        (4, 3): 246,
        (5, 0): 65,
        (5, 1): 201,
        (5, 2): 116,
        (5, 3): 147,
        (5, 4): 0,
    }
    for (r, c), idx in lower_lut.items():
        t = 0.0 if idx == 0 else (1.0 if idx == 255 else (idx + 0.5) / 256.0)
        wasserstein[r, c] = b_vmin + t * (b_vmax - b_vmin)

    fig = plt.figure(figsize=(fig_w, fig_h), dpi=dpi, facecolor="white")

    # Main heatmap axes and two colorbar axes positioned to match target layout
    ax = fig.add_axes([124.2 / 958, 41.5 / 624, 563.0 / 958, 563.0 / 624])
    cax_green = fig.add_axes([705.2 / 958, 36.0 / 624, 28.8 / 958, 574.5 / 624])
    cax_blue = fig.add_axes([838.0 / 958, 33.0 / 624, 29.0 / 958, 580.0 / 624])

    mask_lower = np.tril(np.ones((6, 6), dtype=bool))
    mask_upper = np.triu(np.ones((6, 6), dtype=bool))

    sns.heatmap(
        wasserstein,
        mask=mask_upper,
        cmap="Blues",
        vmin=b_vmin,
        vmax=b_vmax,
        ax=ax,
        cbar_ax=cax_blue,
        xticklabels=x_labels,
        yticklabels=y_labels,
        cbar_kws={
            "label": "Wasserstein Distance",
            "format": mticker.FormatStrFormatter("%.2f"),
        },
    )

    sns.heatmap(
        bottleneck,
        mask=mask_lower,
        cmap="Greens",
        vmin=g_vmin,
        vmax=g_vmax,
        ax=ax,
        cbar_ax=cax_green,
        xticklabels=x_labels,
        yticklabels=y_labels,
        cbar_kws={
            "label": "Bottleneck Distance",
            "format": mticker.FormatStrFormatter("%.2f"),
        },
    )

    ax.tick_params(axis="x", rotation=0, labelsize=10)
    ax.tick_params(axis="y", rotation=0, labelsize=10)

    ticks = np.arange(0.10, 0.91, 0.10)
    for cax, label in [
        (cax_green, "Bottleneck Distance"),
        (cax_blue, "Wasserstein Distance"),
    ]:
        cax.set_yticks(ticks)
        cax.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.2f"))
        cax.tick_params(labelsize=10)
        cax.set_ylabel(label, fontsize=10, labelpad=8)
        for spine in cax.spines.values():
            spine.set_visible(True)
            spine.set_edgecolor("black")
            spine.set_linewidth(0.8)

    fig.savefig("render.png", dpi=dpi)
    plt.close(fig)


if __name__ == "__main__":
    main()
