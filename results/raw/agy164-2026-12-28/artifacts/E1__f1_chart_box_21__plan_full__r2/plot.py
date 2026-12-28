import matplotlib.pyplot as plt


def main():
    dpi = 120
    width_px, height_px = 1068, 585

    # Horizontal boxplot summary statistics (in percentage points)
    # Ordered from bottom (y=1) to top (y=4): NBP, SSP, IBP, BG
    stats = [
        {"label": "NBP", "whislo": 40.46, "q1": 49.74, "med": 58.26, "q3": 69.00, "whishi": 78.36},
        {"label": "SSP", "whislo": 50.46, "q1": 58.36, "med": 67.64, "q3": 77.54, "whishi": 84.67},
        {"label": "IBP", "whislo": 70.26, "q1": 75.95, "med": 81.49, "q3": 84.56, "whishi": 89.95},
        {"label": "BG",  "whislo": 60.15, "q1": 67.18, "med": 76.31, "q3": 83.90, "whishi": 94.56},
    ]
    colors = ["#75147c", "#0000f5", "#377e22", "#824920"]

    fig = plt.figure(figsize=(width_px / dpi, height_px / dpi), dpi=dpi)
    ax = fig.add_axes([
        57 / width_px,
        (height_px - 519.5) / height_px,
        (1032 - 57) / width_px,
        (519.5 - 37) / height_px,
    ])

    bp = ax.bxp(
        stats,
        positions=[1, 2, 3, 4],
        widths=0.45,
        vert=False,
        patch_artist=True,
        showfliers=False,
        boxprops={"linewidth": 1.8, "edgecolor": "black"},
        medianprops={"linewidth": 1.8, "color": "black"},
        whiskerprops={"linewidth": 0.9, "color": "black"},
        capprops={"linewidth": 0.9, "color": "black"},
    )

    for patch, color in zip(bp["boxes"], colors):
        patch.set_facecolor(color)

    ax.set_xlim(0, 100)
    ax.set_ylim(0.5, 4.5)
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.set_xticklabels(["0%", "20%", "40%", "60%", "80%", "100%"])
    ax.set_yticks([1, 2, 3, 4])
    ax.set_yticklabels(["NBP", "SSP", "IBP", "BG"])

    ax.set_xlabel(r"Prediction Accuracy $\nu_{D_1}$", labelpad=2.5)
    ax.set_title("Methods", pad=6.0)
    ax.tick_params(axis="x", length=3.0, pad=3.0)
    ax.tick_params(axis="y", length=3.0, pad=3.5)

    fig.savefig("render.png", dpi=dpi)
    plt.close(fig)


if __name__ == "__main__":
    main()
