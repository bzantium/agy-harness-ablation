import matplotlib.pyplot as plt
import matplotlib.ticker as mtick


def main():
    # Boxplot summary statistics (bottom to top: NBP, SSP, IBP, BG)
    stats = [
        {
            "label": "NBP",
            "whislo": 40.46,
            "q1": 49.74,
            "med": 58.26,
            "q3": 68.97,
            "whishi": 78.36,
        },
        {
            "label": "SSP",
            "whislo": 50.46,
            "q1": 58.36,
            "med": 67.64,
            "q3": 77.54,
            "whishi": 84.67,
        },
        {
            "label": "IBP",
            "whislo": 70.21,
            "q1": 75.90,
            "med": 81.49,
            "q3": 84.56,
            "whishi": 89.95,
        },
        {
            "label": "BG",
            "whislo": 60.15,
            "q1": 67.18,
            "med": 76.31,
            "q3": 83.90,
            "whishi": 94.56,
        },
    ]

    colors = ["#75147c", "#0000f5", "#377e22", "#824920"]

    dpi = 120
    fig, ax = plt.subplots(figsize=(1068 / dpi, 585 / dpi), dpi=dpi)

    bp = ax.bxp(
        stats,
        vert=False,
        widths=0.45,
        patch_artist=True,
        showfliers=False,
        boxprops=dict(edgecolor="black", linewidth=1.9),
        medianprops=dict(color="black", linewidth=1.9),
        whiskerprops=dict(color="black", linewidth=0.75),
        capprops=dict(color="black", linewidth=0.75),
    )

    for patch, color in zip(bp["boxes"], colors):
        patch.set_facecolor(color)

    ax.set_xlim(0, 100)
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))

    ax.set_title("Methods", fontsize=12, pad=6.0)
    ax.set_xlabel(r"Prediction Accuracy $\nu_{D_1}$", fontsize=10, labelpad=3.0)

    ax.tick_params(axis="x", labelsize=10, length=3.2, width=0.7, pad=3.0)
    ax.tick_params(axis="y", labelsize=10, length=3.2, width=0.7, pad=3.5)

    for spine in ax.spines.values():
        spine.set_linewidth(0.7)

    fig.subplots_adjust(
        left=57 / 1068,
        right=1032 / 1068,
        bottom=1 - 519.5 / 585,
        top=1 - 37 / 585,
    )

    fig.savefig("render.png", dpi=dpi)
    plt.close(fig)


if __name__ == "__main__":
    main()
