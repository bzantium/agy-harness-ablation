import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter


def main():
    # Five-number summaries (in %) for each method, ordered bottom to top
    stats = [
        {
            "label": "NBP",
            "whislo": 40.462,
            "q1": 49.744,
            "med": 58.256,
            "q3": 68.974,
            "whishi": 78.359,
        },
        {
            "label": "SSP",
            "whislo": 50.462,
            "q1": 58.359,
            "med": 67.641,
            "q3": 77.538,
            "whishi": 84.667,
        },
        {
            "label": "IBP",
            "whislo": 70.205,
            "q1": 75.897,
            "med": 81.487,
            "q3": 84.564,
            "whishi": 89.949,
        },
        {
            "label": "BG",
            "whislo": 60.154,
            "q1": 67.179,
            "med": 76.308,
            "q3": 83.897,
            "whishi": 94.564,
        },
    ]

    box_colors = ["#75147c", "#0000f5", "#377e22", "#824920"]

    width_px, height_px = 1068, 585
    dpi = 120

    fig, ax = plt.subplots(figsize=(width_px / dpi, height_px / dpi), dpi=dpi)
    fig.subplots_adjust(
        left=57.0 / width_px,
        right=1032.0 / width_px,
        bottom=(height_px - 519.5) / height_px,
        top=(height_px - 37.0) / height_px,
    )

    bxp = ax.bxp(
        stats,
        positions=[1, 2, 3, 4],
        vert=False,
        widths=0.45,
        patch_artist=True,
        showfliers=False,
        boxprops=dict(edgecolor="black", linewidth=2.0),
        medianprops=dict(color="black", linewidth=2.0),
        whiskerprops=dict(color="black", linewidth=0.8),
        capprops=dict(color="black", linewidth=0.8),
    )

    for patch, color in zip(bxp["boxes"], box_colors):
        patch.set_facecolor(color)

    ax.set_xlim(0, 100)
    ax.set_ylim(0.5, 4.5)
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))

    ax.tick_params(axis="x", pad=2.8)
    ax.tick_params(axis="y", pad=3.5)

    ax.set_xlabel(r"Prediction Accuracy $\nu_{D_1}$", labelpad=3.2)
    ax.set_title("Methods", pad=6.0)

    fig.savefig("render.png", dpi=dpi)
    plt.close(fig)


if __name__ == "__main__":
    main()
