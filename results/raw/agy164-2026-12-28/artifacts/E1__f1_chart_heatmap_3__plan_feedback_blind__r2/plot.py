import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns


def main():
    # Model names along y-axis and abbreviated labels along x-axis
    y_labels = ["ada", "mistral", "distilroberta", "mpnet", "MiniLM", "qa-distilbert"]
    x_labels = ["ada", "mis", "dis", "mpn", "Min", "qad"]

    # Upper triangle: Bottleneck Distance (Greens colormap)
    # Colorbar scale: vmin ~ 0.02044, vmax ~ 0.96357
    bottleneck = np.full((6, 6), np.nan)
    bottleneck[0, 1] = 0.7149
    bottleneck[0, 2] = 0.6043
    bottleneck[0, 3] = 0.5491
    bottleneck[0, 4] = 0.4238
    bottleneck[0, 5] = 0.6485
    bottleneck[1, 2] = 0.9636
    bottleneck[1, 3] = 0.3833
    bottleneck[1, 4] = 0.7922
    bottleneck[1, 5] = 0.5343
    bottleneck[2, 3] = 0.0886
    bottleneck[2, 4] = 0.0204
    bottleneck[2, 5] = 0.8328
    bottleneck[3, 4] = 0.4643
    bottleneck[3, 5] = 0.7812
    bottleneck[4, 5] = 0.4201

    # Lower triangle: Wasserstein Distance (Blues colormap)
    # Colorbar scale: vmin ~ 0.01893, vmax ~ 0.97877
    wasserstein = np.full((6, 6), np.nan)
    wasserstein[1, 0] = 0.4370
    wasserstein[2, 0] = 0.5720
    wasserstein[2, 1] = 0.9244
    wasserstein[3, 0] = 0.7819
    wasserstein[3, 1] = 0.8719
    wasserstein[3, 2] = 0.9788
    wasserstein[4, 0] = 0.1220
    wasserstein[4, 1] = 0.6395
    wasserstein[4, 2] = 0.1445
    wasserstein[4, 3] = 0.9432
    wasserstein[5, 0] = 0.2645
    wasserstein[5, 1] = 0.7744
    wasserstein[5, 2] = 0.4557
    wasserstein[5, 3] = 0.5720
    wasserstein[5, 4] = 0.0189

    mask_upper = np.tril(np.ones((6, 6), dtype=bool))
    mask_lower = np.triu(np.ones((6, 6), dtype=bool))

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10.1,
        "axes.labelsize": 10.1,
        "xtick.labelsize": 10.1,
        "ytick.labelsize": 10.1,
    })

    W, H = 958, 624
    dpi = 120
    fig = plt.figure(figsize=(W / dpi, H / dpi), dpi=dpi, facecolor="white")

    # Main square heatmap axes and the two vertical colorbar axes
    ax = fig.add_axes([124.5 / W, (H - 583.5) / H, 563.0 / W, 564.0 / H])
    cax_green = fig.add_axes([705.2 / W, (H - 588.0) / H, 29.0 / W, 573.5 / H])
    cax_blue = fig.add_axes([838.0 / W, (H - 591.0) / H, 29.0 / W, 579.5 / H])

    # Lower triangle (Wasserstein Distance, Blues)
    sns.heatmap(
        wasserstein,
        mask=mask_lower,
        cmap="Blues",
        ax=ax,
        cbar=True,
        cbar_ax=cax_blue,
        xticklabels=x_labels,
        yticklabels=y_labels,
        cbar_kws={"label": "Wasserstein Distance", "format": "%.2f"},
    )

    # Upper triangle (Bottleneck Distance, Greens)
    sns.heatmap(
        bottleneck,
        mask=mask_upper,
        cmap="Greens",
        ax=ax,
        cbar=True,
        cbar_ax=cax_green,
        xticklabels=x_labels,
        yticklabels=y_labels,
        cbar_kws={"label": "Bottleneck Distance", "format": "%.2f"},
    )

    ax.set_xticklabels(x_labels, rotation=0)
    ax.set_yticklabels(y_labels, rotation=0)
    ax.tick_params(axis="x", which="major", length=3.0, width=0.8, pad=3.0)
    ax.tick_params(axis="y", which="major", length=3.0, width=0.8, pad=4.0)

    ticks = np.arange(0.10, 0.95, 0.10)
    for cax, label in [(cax_green, "Bottleneck Distance"), (cax_blue, "Wasserstein Distance")]:
        cax.set_yticks(ticks)
        cax.set_yticklabels([f"{v:.2f}" for v in ticks])
        cax.set_ylabel(label, labelpad=8.5)
        cax.tick_params(axis="y", which="major", length=3.0, width=0.8, pad=4.0)
        for spine in cax.spines.values():
            spine.set_visible(True)
            spine.set_edgecolor("black")
            spine.set_linewidth(0.8)

    fig.savefig("render.png", dpi=dpi, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
