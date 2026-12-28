import numpy as np
import matplotlib.pyplot as plt


def main():
    # Model names for y-axis (full) and x-axis (abbreviated)
    y_labels = [
        "ada",
        "mistral",
        "distilroberta",
        "mpnet",
        "MiniLM",
        "qa-distilbert",
    ]
    x_labels = ["ada", "mis", "dis", "mpn", "Min", "qad"]

    # Upper triangle: Bottleneck Distance (Greens colormap)
    bottleneck = np.full((6, 6), np.nan)
    bottleneck_entries = {
        (0, 1): 0.7150,
        (0, 2): 0.6045,
        (0, 3): 0.5455,
        (0, 4): 0.4239,
        (0, 5): 0.6450,
        (1, 2): 0.9620,
        (1, 3): 0.3833,
        (1, 4): 0.7924,
        (1, 5): 0.5308,
        (2, 3): 0.0885,
        (2, 4): 0.0221,
        (2, 5): 0.8315,
        (3, 4): 0.4608,
        (3, 5): 0.7795,
        (4, 5): 0.4202,
    }
    for (r, c), val in bottleneck_entries.items():
        bottleneck[r, c] = val

    # Lower triangle: Wasserstein Distance (Blues colormap)
    wasserstein = np.full((6, 6), np.nan)
    wasserstein_entries = {
        (1, 0): 0.4355,
        (2, 0): 0.5685,
        (2, 1): 0.9257,
        (3, 0): 0.7790,
        (3, 1): 0.8712,
        (3, 2): 0.9784,
        (4, 0): 0.1212,
        (4, 1): 0.6400,
        (4, 2): 0.1420,
        (4, 3): 0.9445,
        (5, 0): 0.2641,
        (5, 1): 0.7754,
        (5, 2): 0.4558,
        (5, 3): 0.5685,
        (5, 4): 0.0197,
    }
    for (r, c), val in wasserstein_entries.items():
        wasserstein[r, c] = val

    dpi = 120
    plt.rcParams.update({"font.size": 10})

    fig, ax = plt.subplots(figsize=(8.02, 6.26), dpi=dpi)

    cbar_ticks = np.arange(0.1, 1.0, 0.1)

    # Lower triangle (Blues, rightmost colorbar)
    im_wass = ax.imshow(wasserstein, cmap="Blues", interpolation="nearest")
    cbar_wass = fig.colorbar(
        im_wass,
        ax=ax,
        fraction=0.0472,
        pad=0.138,
        ticks=cbar_ticks,
        format="%.2f",
    )
    cbar_wass.set_label("Wasserstein Distance", labelpad=9)

    # Upper triangle (Greens, inner colorbar)
    im_bot = ax.imshow(bottleneck, cmap="Greens", interpolation="nearest")
    cbar_bot = fig.colorbar(
        im_bot,
        ax=ax,
        fraction=0.0472,
        pad=0.0295,
        ticks=cbar_ticks,
        format="%.2f",
    )
    cbar_bot.set_label("Bottleneck Distance", labelpad=9)

    ax.set_yticks(range(len(y_labels)))
    ax.set_yticklabels(y_labels)
    ax.set_xticks(range(len(x_labels)))
    ax.set_xticklabels(x_labels)

    for spine in ax.spines.values():
        spine.set_visible(False)

    fig.savefig("render.png", bbox_inches="tight", pad_inches=0.095, dpi=dpi)
    plt.close(fig)


if __name__ == "__main__":
    main()
