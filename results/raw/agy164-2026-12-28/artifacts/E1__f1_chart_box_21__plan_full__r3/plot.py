import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick


def main():
    # Boxplot 5-number summaries (in percent, 0-100 scale), bottom to top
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
    fig.subplots_adjust(
        left=57.0 / 1068,
        right=1032.0 / 1068,
        bottom=(585 - 519.5) / 585,
        top=(585 - 37.0) / 585,
    )

    for spine in ax.spines.values():
        spine.set_linewidth(0.7)

    bxp = ax.bxp(
        stats,
        vert=False,
        widths=0.45,
        patch_artist=True,
        showfliers=False,
        boxprops=dict(edgecolor="black", linewidth=1.85),
        medianprops=dict(color="black", linewidth=1.85),
        whiskerprops=dict(color="black", linewidth=0.8),
        capprops=dict(color="black", linewidth=0.8),
    )

    for patch, color in zip(bxp["boxes"], colors):
        patch.set_facecolor(color)

    ax.set_xlim(0, 100)
    ax.set_ylim(0.5, 4.5)
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))

    ax.tick_params(axis="x", which="major", labelsize=10.2, length=3.0, width=0.7, pad=3.0)
    ax.tick_params(axis="y", which="major", labelsize=10.0, length=3.0, width=0.7, pad=3.8)
    ax.set_xlabel(r"Prediction Accuracy $\nu_{D_1}$", fontsize=10, labelpad=3.2)
    ax.set_title("Methods", fontsize=12, pad=6.0)

    fig.savefig("render.png", dpi=dpi)
    plt.close(fig)


if __name__ == "__main__":
    main()
