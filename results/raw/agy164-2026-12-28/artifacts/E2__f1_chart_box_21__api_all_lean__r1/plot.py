import matplotlib.pyplot as plt


def main():
    # Boxplot five-number summaries (bottom to top: NBP, SSP, IBP, BG)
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

    colors = ["#75147c", "#0000f5", "#377e22", "#824920"]

    fig, ax = plt.subplots(figsize=(10.68, 5.85), dpi=100)
    fig.subplots_adjust(
        left=57 / 1068,
        right=1032 / 1068,
        bottom=1 - 519.5 / 585,
        top=1 - 37 / 585,
    )

    bxp = ax.bxp(
        stats,
        vert=False,
        widths=0.45,
        showfliers=False,
        patch_artist=True,
        boxprops=dict(edgecolor="black", linewidth=2.2),
        medianprops=dict(color="black", linewidth=2.2),
        whiskerprops=dict(color="black", linewidth=1.0),
        capprops=dict(color="black", linewidth=1.0),
    )

    for patch, color in zip(bxp["boxes"], colors):
        patch.set_facecolor(color)

    ax.set_xlim(0, 100)
    ax.set_ylim(0.5, 4.5)

    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.set_xticklabels(["0%", "20%", "40%", "60%", "80%", "100%"])
    ax.tick_params(axis="x", labelsize=12, pad=4.0)
    ax.tick_params(axis="y", labelsize=12, pad=5.5)

    ax.set_title("Methods", fontsize=15, pad=9.5)
    ax.set_xlabel(r"Prediction Accuracy $\nu_{D_1}$", fontsize=12, labelpad=3.5)

    fig.savefig("render.png", dpi=100)
    plt.close(fig)


if __name__ == "__main__":
    main()
