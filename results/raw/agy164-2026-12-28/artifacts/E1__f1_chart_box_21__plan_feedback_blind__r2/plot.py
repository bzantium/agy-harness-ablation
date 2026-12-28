import matplotlib.pyplot as plt
import matplotlib.ticker as mtick


def main():
    # Boxplot summary statistics (in percent) extracted from target.png
    # Order is bottom-to-top on the y-axis: NBP, SSP, IBP, BG
    stats = [
        {
            "label": "NBP",
            "whislo": 40.462,
            "q1": 49.744,
            "med": 58.256,
            "q3": 68.974,
            "whishi": 78.410,
        },
        {
            "label": "SSP",
            "whislo": 50.513,
            "q1": 58.359,
            "med": 67.641,
            "q3": 77.538,
            "whishi": 84.667,
        },
        {
            "label": "IBP",
            "whislo": 70.256,
            "q1": 75.897,
            "med": 81.487,
            "q3": 84.564,
            "whishi": 90.000,
        },
        {
            "label": "BG",
            "whislo": 60.154,
            "q1": 67.179,
            "med": 76.308,
            "q3": 83.897,
            "whishi": 94.615,
        },
    ]

    # Exact fill colors matching target.png (bottom-to-top: NBP, SSP, IBP, BG)
    colors = ["#75147c", "#0000f5", "#377e22", "#824920"]

    dpi = 120
    width_px, height_px = 1068, 585
    fig = plt.figure(figsize=(width_px / dpi, height_px / dpi), dpi=dpi)

    # Exact axes placement matching target.png spines
    ax = fig.add_axes(
        [
            57.0 / width_px,
            (height_px - 519.5) / height_px,
            (1032.0 - 57.0) / width_px,
            (519.5 - 37.0) / height_px,
        ]
    )

    bp = ax.bxp(
        stats,
        vert=False,
        patch_artist=True,
        showfliers=False,
        boxprops=dict(linewidth=2.0, edgecolor="black"),
        medianprops=dict(linewidth=2.0, color="black"),
        whiskerprops=dict(linewidth=1.0, color="black"),
        capprops=dict(linewidth=1.0, color="black"),
    )

    for patch, color in zip(bp["boxes"], colors):
        patch.set_facecolor(color)

    ax.set_xlim(0, 100)
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))

    ax.set_xlabel(r"Prediction Accuracy $\nu_{D_1}$", labelpad=1.5)
    ax.set_title("Methods")

    fig.savefig("render.png", dpi=dpi)
    plt.close(fig)


if __name__ == "__main__":
    main()
