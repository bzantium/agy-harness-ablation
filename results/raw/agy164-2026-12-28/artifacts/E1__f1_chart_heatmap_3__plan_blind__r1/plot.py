import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main():
    # Axis labels: full model names on y-axis, 3-character abbreviations on x-axis
    ylabels = ["ada", "mistral", "distilroberta", "mpnet", "MiniLM", "qa-distilbert"]
    xlabels = ["ada", "mis", "dis", "mpn", "Min", "qad"]

    # Colorbar data ranges (min and max of each pairwise distance matrix)
    g_vmin, g_vmax = 0.02044, 0.96275  # Bottleneck Distance (upper triangle, Greens)
    b_vmin, b_vmax = 0.01893, 0.97794  # Wasserstein Distance (lower triangle, Blues)

    # Upper-triangle matrix: Bottleneck Distance
    bottleneck = np.array(
        [
            [np.nan, 0.7143, 0.6039, 0.5450, 0.4235, 0.6444],
            [np.nan, np.nan, 0.96275, 0.3830, 0.7916, 0.5303],
            [np.nan, np.nan, np.nan, 0.0885, 0.02044, 0.8321],
            [np.nan, np.nan, np.nan, np.nan, 0.4603, 0.7805],
            [np.nan, np.nan, np.nan, np.nan, np.nan, 0.4162],
            [np.nan, np.nan, np.nan, np.nan, np.nan, np.nan],
        ],
        dtype=float,
    )

    # Lower-triangle matrix: Wasserstein Distance
    wasserstein = np.array(
        [
            [np.nan, np.nan, np.nan, np.nan, np.nan, np.nan],
            [0.4366, np.nan, np.nan, np.nan, np.nan, np.nan],
            [0.5677, 0.9236, np.nan, np.nan, np.nan, np.nan],
            [0.7775, 0.8712, 0.97794, np.nan, np.nan, np.nan],
            [0.1182, 0.6389, 0.1407, 0.9423, np.nan, np.nan],
            [0.2643, 0.7738, 0.4553, 0.5677, 0.01893, np.nan],
        ],
        dtype=float,
    )

    # Figure geometry matching target.png (958 x 624 px at 120 dpi)
    width_px, height_px = 958, 624
    dpi = 120
    fontsize = 10.0

    def pix_to_rect(x0, x1, y_top, y_bot):
        return [
            x0 / width_px,
            (height_px - y_bot) / height_px,
            (x1 - x0) / width_px,
            (y_bot - y_top) / height_px,
        ]

    fig = plt.figure(
        figsize=(width_px / dpi, height_px / dpi),
        dpi=dpi,
        facecolor="white",
    )

    ax = fig.add_axes(pix_to_rect(124.7, 687.3, 19.7, 583.7))
    cax_green = fig.add_axes(pix_to_rect(705.2, 734.0, 14.2, 588.0))
    cax_blue = fig.add_axes(pix_to_rect(838.0, 867.0, 11.2, 591.0))

    # Plot both triangular heatmaps on the same axes
    im_blue = ax.imshow(
        wasserstein,
        cmap="Blues",
        vmin=b_vmin,
        vmax=b_vmax,
        aspect="auto",
        interpolation="nearest",
    )
    im_green = ax.imshow(
        bottleneck,
        cmap="Greens",
        vmin=g_vmin,
        vmax=g_vmax,
        aspect="auto",
        interpolation="nearest",
    )

    # Axis ticks and labels
    ax.set_xticks(range(len(xlabels)))
    ax.set_xticklabels(xlabels, fontsize=fontsize)
    ax.set_yticks(range(len(ylabels)))
    ax.set_yticklabels(ylabels, fontsize=fontsize)
    ax.tick_params(axis="y", length=3.5, pad=3.5)
    ax.tick_params(axis="x", length=3.2, pad=2.8)
    for spine in ax.spines.values():
        spine.set_visible(False)

    # Colorbar ticks: 0.10 to 0.90 in steps of 0.10
    cbar_ticks = np.arange(0.10, 0.95, 0.10)

    cbar_green = fig.colorbar(im_green, cax=cax_green, format="%.2f", ticks=cbar_ticks)
    cbar_green.set_label("Bottleneck Distance", fontsize=fontsize, labelpad=8.5)
    cbar_green.ax.tick_params(labelsize=fontsize, length=3.5, pad=3.5)

    cbar_blue = fig.colorbar(im_blue, cax=cax_blue, format="%.2f", ticks=cbar_ticks)
    cbar_blue.set_label("Wasserstein Distance", fontsize=fontsize, labelpad=8.5)
    cbar_blue.ax.tick_params(labelsize=fontsize, length=3.5, pad=3.5)

    fig.savefig("render.png", dpi=dpi, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
