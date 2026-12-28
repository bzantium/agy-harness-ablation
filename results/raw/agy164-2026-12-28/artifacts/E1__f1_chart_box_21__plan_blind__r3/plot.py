import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker


def main():
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 12,
        "mathtext.fontset": "dejavusans",
        "axes.linewidth": 1.0,
        "xtick.major.size": 3.5,
        "ytick.major.size": 3.5,
        "xtick.major.width": 0.9,
        "ytick.major.width": 0.9,
        "xtick.major.pad": 4.5,
        "ytick.major.pad": 5.0,
    })

    # Target image dimensions: 1068 x 585 px
    fig = plt.figure(figsize=(10.68, 5.85), dpi=100, facecolor="white")

    # Axes bounding box matching target.png:
    # x: [57..1032] (width 975 px), y from top: [37..519.5] (height 482.5 px)
    ax = fig.add_axes([57 / 1068, (585 - 519.5) / 585, 975 / 1068, 482.5 / 585])
    ax.set_facecolor("white")

    # Five-number summaries (%) ordered bottom-to-top: NBP, SSP, IBP, BG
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

    bp = ax.bxp(
        stats,
        positions=[1, 2, 3, 4],
        vert=False,
        widths=0.45,
        patch_artist=True,
        showfliers=False,
        boxprops=dict(edgecolor="black", linewidth=2.2),
        medianprops=dict(color="black", linewidth=2.2),
        whiskerprops=dict(color="black", linewidth=1.0),
        capprops=dict(color="black", linewidth=1.0),
    )

    for patch, color in zip(bp["boxes"], colors):
        patch.set_facecolor(color)

    ax.set_xlim(0, 100)
    ax.set_ylim(0.5, 4.5)

    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.xaxis.set_major_formatter(mticker.PercentFormatter(xmax=100, decimals=0))

    ax.set_yticks([1, 2, 3, 4])
    ax.set_yticklabels(["NBP", "SSP", "IBP", "BG"])

    ax.set_title("Methods", fontsize=14.5, pad=7.5)
    ax.set_xlabel(r"Prediction Accuracy $\nu_{D_1}$", fontsize=12, labelpad=2.5)

    fig.savefig("render.png", dpi=100)
    plt.close(fig)


if __name__ == "__main__":
    main()
