import matplotlib.pyplot as plt
import matplotlib.ticker as mtick


def main():
    # Summary statistics extracted from target.png (in percentage units, 0-100)
    # Ordered bottom to top: NBP, SSP, IBP, BG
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

    colors = [
        "#75147c",  # NBP (purple)
        "#0000f5",  # SSP (blue)
        "#377e22",  # IBP (green)
        "#824920",  # BG (brown)
    ]

    dpi = 120
    fig_w, fig_h = 1068 / dpi, 585 / dpi
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), dpi=dpi)

    # Match exact axes box placement from target.png
    fig.subplots_adjust(
        left=57 / 1068,
        right=1032 / 1068,
        bottom=(585 - 519.5) / 585,
        top=(585 - 37) / 585,
    )

    bxp = ax.bxp(
        stats,
        vert=False,
        widths=0.45,
        patch_artist=True,
        showfliers=False,
        boxprops=dict(linewidth=1.8, edgecolor="black"),
        medianprops=dict(linewidth=1.8, color="black"),
        whiskerprops=dict(linewidth=0.65, color="black"),
        capprops=dict(linewidth=0.65, color="black"),
    )

    for patch, color in zip(bxp["boxes"], colors):
        patch.set_facecolor(color)

    ax.set_xlim(0, 100)
    ax.set_ylim(0.5, 4.5)
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.xaxis.set_major_formatter(mtick.PercentFormatter(xmax=100, decimals=0))
    ax.tick_params(axis="x", length=3.0, pad=3.2)
    ax.tick_params(axis="y", length=3.0, pad=4.0)

    ax.set_title("Methods")
    ax.set_xlabel(r"Prediction Accuracy $\nu_{D_1}$", labelpad=2.5)

    fig.savefig("render.png", dpi=dpi)
    plt.close(fig)


if __name__ == "__main__":
    main()
