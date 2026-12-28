import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np


def main():
    # Image geometry calibrated to match target.png (1188 x 790 px at 100 dpi)
    dpi = 100
    fig_w, fig_h = 11.88, 7.90

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 12.0,
        "axes.titlesize": 14.4,
        "axes.labelsize": 12.0,
        "xtick.labelsize": 12.0,
        "ytick.labelsize": 12.0,
        "legend.fontsize": 12.0,
        "xtick.major.size": 3.5,
        "ytick.major.size": 3.5,
        "xtick.major.pad": 4.5,
        "ytick.major.pad": 5.0,
    })

    categories = ["Q1", "Q2", "Q3", "Q4", "Year-End"]
    positions = [0.0, 1.5, 3.0, 4.5, 6.0]
    half_width = 0.400

    # ColorBrewer Set1 first 5 colors
    colors = [
        (228 / 255, 26 / 255, 28 / 255),   # Red (Q1)
        (55 / 255, 126 / 255, 184 / 255),  # Blue (Q2)
        (77 / 255, 175 / 255, 74 / 255),   # Green (Q3)
        (152 / 255, 78 / 255, 163 / 255),  # Purple (Q4)
        (255 / 255, 127 / 255, 0 / 255),   # Orange (Year-End)
    ]

    # Gaussian KDE basis knots and bandwidth matching each half-violin distribution
    knots = np.linspace(-0.08, 1.08, 30)
    bw = 0.045
    y_grid = np.linspace(0.0, 1.0, 400)
    kernel = np.exp(-0.5 * ((y_grid[:, None] - knots[None, :]) / bw) ** 2)

    kde_weights = {
        ("Q1", "Comcast"): [
            0.0, 0.0, 0.0289, 0.1023, 0.199, 0.1841, 0.169, 0.2292, 0.3889, 0.4038,
            0.3327, 0.2421, 0.2149, 0.1757, 0.1551, 0.0715, 0.0512, 0.0289, 0.0247, 0.0,
            0.0, 0.0, 0.0, 0.0236, 0.0038, 0.0, 0.0, 0.0, 0.0, 0.0,
        ],
        ("Q1", "Verizon"): [
            0.081, 0.0, 0.0, 0.0, 0.0455, 0.0499, 0.0554, 0.1194, 0.107, 0.1815,
            0.1745, 0.2481, 0.2658, 0.3284, 0.3428, 0.3623, 0.3602, 0.3454, 0.3464, 0.3315,
            0.3194, 0.3002, 0.2926, 0.2986, 0.268, 0.2234, 0.1297, 0.0821, 0.0225, 0.0,
        ],
        ("Q2", "Comcast"): [
            0.0, 0.0353, 0.066, 0.1197, 0.1677, 0.2127, 0.2495, 0.2812, 0.3204, 0.3359,
            0.3728, 0.3449, 0.3673, 0.3259, 0.3313, 0.2725, 0.2479, 0.1933, 0.1837, 0.1499,
            0.1481, 0.1104, 0.0876, 0.0531, 0.025, 0.0171, 0.0, 0.0, 0.0, 0.0,
        ],
        ("Q2", "Verizon"): [
            0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
            0.0, 0.0213, 0.0, 0.0019, 0.0831, 0.0, 0.086, 0.0, 0.0918, 0.0597,
            0.1318, 0.1726, 0.2215, 0.219, 0.3113, 0.3977, 0.4235, 0.2328, 0.0479, 0.0,
        ],
        ("Q3", "Comcast"): [
            0.0424, 0.0, 0.0, 0.0231, 0.0316, 0.0589, 0.0801, 0.1091, 0.1252, 0.1358,
            0.1316, 0.1365, 0.151, 0.1806, 0.2136, 0.2574, 0.2972, 0.343, 0.3704, 0.3713,
            0.3263, 0.2699, 0.2094, 0.1774, 0.1358, 0.1167, 0.0669, 0.0615, 0.0165, 0.0,
        ],
        ("Q3", "Verizon"): [
            0.0, 0.0467, 0.0594, 0.1079, 0.1487, 0.2082, 0.2608, 0.3201, 0.3504, 0.3742,
            0.3538, 0.3336, 0.2824, 0.2453, 0.2011, 0.1892, 0.1898, 0.2115, 0.234, 0.2456,
            0.2432, 0.2225, 0.1911, 0.1509, 0.1063, 0.0706, 0.0323, 0.0233, 0.0, 0.0,
        ],
        ("Q4", "Comcast"): [
            0.0, 0.0, 0.0718, 0.1272, 0.2861, 0.317, 0.3839, 0.3323, 0.379, 0.331,
            0.3569, 0.2594, 0.2764, 0.1827, 0.2436, 0.1323, 0.212, 0.0595, 0.1667, 0.0,
            0.0953, 0.0009, 0.0, 0.0151, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
        ],
        ("Q4", "Verizon"): [
            0.0154, 0.0369, 0.0774, 0.1438, 0.1793, 0.2094, 0.2217, 0.2685, 0.2896, 0.3288,
            0.3326, 0.3747, 0.3475, 0.3665, 0.2993, 0.3208, 0.2248, 0.2537, 0.1317, 0.1923,
            0.0676, 0.1425, 0.0228, 0.0623, 0.0085, 0.0, 0.0, 0.0, 0.0, 0.0,
        ],
        ("Year-End", "Comcast"): [
            0.0, 0.0, 0.0, 0.0229, 0.0914, 0.1085, 0.2743, 0.3141, 0.3953, 0.3364,
            0.3724, 0.3068, 0.3095, 0.2372, 0.2574, 0.1959, 0.2411, 0.1312, 0.1583, 0.0526,
            0.1006, 0.0, 0.0102, 0.0008, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
        ],
        ("Year-End", "Verizon"): [
            0.0296, 0.0, 0.0612, 0.0821, 0.1648, 0.2149, 0.2909, 0.3208, 0.3698, 0.3622,
            0.3598, 0.3008, 0.2761, 0.2441, 0.2567, 0.2343, 0.214, 0.15, 0.1192, 0.0869,
            0.0794, 0.068, 0.0366, 0.0316, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
        ],
    }

    fig, ax = plt.subplots(figsize=(fig_w, fig_h), dpi=dpi)
    fig.subplots_adjust(
        left=72.3 / 1188.0,
        right=1175.0 / 1188.0,
        bottom=1.0 - 666.5 / 790.0,
        top=1.0 - 37.0 / 790.0,
    )

    for pos, cat, color in zip(positions, categories, colors):
        # Right half: Comcast (alpha=0.6), drawn first
        d_comcast = kernel @ np.asarray(kde_weights[(cat, "Comcast")])
        d_comcast = d_comcast / d_comcast.max() * half_width
        ax.fill_betweenx(
            y_grid,
            pos,
            pos + d_comcast,
            color=color,
            alpha=0.6,
            edgecolor="black",
            linewidth=1.10,
        )

        # Left half: Verizon (alpha=0.3), drawn second
        d_verizon = kernel @ np.asarray(kde_weights[(cat, "Verizon")])
        d_verizon = d_verizon / d_verizon.max() * half_width
        ax.fill_betweenx(
            y_grid,
            pos - d_verizon,
            pos,
            color=color,
            alpha=0.3,
            edgecolor="black",
            linewidth=1.10,
        )

    ax.set_xlim(-1.402, 7.402)
    ax.set_ylim(0.0, 1.0)
    ax.set_xticks(positions)
    ax.set_xticklabels(categories)
    ax.set_yticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_ylabel("Internet Traffic (GB)", labelpad=3.5)
    ax.set_title("Quarterly Internet Traffic Distribution for ISPs", pad=7.2)

    legend_handles = [
        Line2D(
            [0], [0],
            marker="o",
            color="w",
            markerfacecolor="black",
            markeredgecolor="none",
            alpha=0.6,
            markersize=12.0,
            label="Comcast",
        ),
        Line2D(
            [0], [0],
            marker="o",
            color="w",
            markerfacecolor="black",
            markeredgecolor="none",
            alpha=0.3,
            markersize=12.0,
            label="Verizon",
        ),
    ]
    fig.legend(
        handles=legend_handles,
        loc="lower center",
        bbox_to_anchor=(593.0 / 1188.0, 12.0 / 790.0),
        ncol=2,
        borderaxespad=0.0,
    )

    fig.savefig("render.png", dpi=dpi)
    plt.close(fig)


if __name__ == "__main__":
    main()
