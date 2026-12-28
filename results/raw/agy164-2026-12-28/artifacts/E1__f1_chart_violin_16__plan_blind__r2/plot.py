import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np


def eval_kde(y_grid, centers, weights, sigma=0.055):
    """Evaluate a normalized Gaussian kernel density estimate on y_grid."""
    kernels = np.exp(-0.5 * ((y_grid[:, None] - centers[None, :]) / sigma) ** 2)
    density = kernels @ np.asarray(weights, dtype=float)
    peak = density.max()
    return density / peak if peak > 0 else density


def main():
    plt.rcParams.update(plt.rcParamsDefault)
    plt.rcParams["font.size"] = 12

    quarters = ["Q1", "Q2", "Q3", "Q4", "Year-End"]
    positions = [0.0, 1.5, 3.0, 4.5, 6.0]
    colors = ["#e41a1c", "#377eb8", "#4daf4a", "#984ea3", "#ff7f00"]
    half_width = 0.4

    kernel_centers = np.linspace(-0.08, 1.08, 30)
    y_grid = np.linspace(0.0, 1.0, 500)

    # Left half (Verizon, alpha=0.3) and right half (Comcast, alpha=0.6) KDE weights
    verizon_weights = [
        [0.0, 0.0, 0.0018, 0.0331, 0.0, 0.0675, 0.0299, 0.1009, 0.095, 0.1337,
         0.1664, 0.1614, 0.2797, 0.1799, 0.4205, 0.113, 0.5327, 0.0121, 0.5629, 0.0,
         0.5216, 0.0019, 0.452, 0.0597, 0.3934, 0.0621, 0.1903, 0.0111, 0.034, 0.0],
        [0.0, 0.0055, 0.0, 0.0002, 0.0048, 0.0, 0.0, 0.0056, 0.0, 0.0,
         0.0, 0.0034, 0.0348, 0.0, 0.0339, 0.0614, 0.0315, 0.0039, 0.0856, 0.0421,
         0.0902, 0.1661, 0.187, 0.1541, 0.2505, 0.3239, 0.4551, 0.1577, 0.0, 0.0],
        [0.0218, 0.0361, 0.0024, 0.1717, 0.0, 0.3121, 0.0587, 0.4255, 0.1377, 0.4569,
         0.1702, 0.3727, 0.1702, 0.2198, 0.184, 0.0723, 0.2779, 0.0, 0.3961, 0.0,
         0.3845, 0.0399, 0.2675, 0.0461, 0.1388, 0.0226, 0.0406, 0.0094, 0.0, 0.0],
        [0.0288, 0.0, 0.085, 0.0885, 0.2034, 0.1075, 0.2535, 0.1271, 0.3501, 0.1491,
         0.3957, 0.1881, 0.4133, 0.1772, 0.3724, 0.1338, 0.3192, 0.0775, 0.2232, 0.0585,
         0.1248, 0.08, 0.0315, 0.0512, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        [0.0, 0.0405, 0.0, 0.0976, 0.1178, 0.1763, 0.2673, 0.2166, 0.381, 0.2142,
         0.3991, 0.153, 0.3002, 0.1261, 0.2691, 0.1524, 0.2282, 0.0686, 0.1527, 0.0,
         0.1371, 0.0, 0.0691, 0.0104, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    ]

    comcast_weights = [
        [0.0, 0.0, 0.0069, 0.0477, 0.2579, 0.0765, 0.2175, 0.0, 0.5468, 0.1787,
         0.4505, 0.003, 0.3381, 0.0082, 0.2389, 0.0, 0.0284, 0.0556, 0.0, 0.0,
         0.0, 0.0, 0.0, 0.0109, 0.0021, 0.0, 0.0, 0.0, 0.0, 0.0],
        [0.0, 0.0308, 0.0299, 0.1248, 0.1061, 0.212, 0.1666, 0.2654, 0.2306, 0.3075,
         0.2793, 0.3208, 0.2541, 0.3261, 0.2052, 0.3108, 0.0986, 0.2697, 0.0211, 0.2514,
         0.0, 0.1937, 0.0049, 0.0642, 0.0228, 0.0, 0.0, 0.0, 0.0, 0.0],
        [0.0137, 0.0, 0.0, 0.0192, 0.024, 0.0511, 0.0606, 0.0997, 0.0958, 0.1282,
         0.0914, 0.126, 0.0995, 0.1726, 0.1424, 0.2475, 0.2022, 0.3221, 0.2802, 0.3367,
         0.2652, 0.2116, 0.1851, 0.1142, 0.1534, 0.047, 0.103, 0.0198, 0.0, 0.0576],
        [0.0, 0.0, 0.0541, 0.0469, 0.3332, 0.1674, 0.4433, 0.1446, 0.4232, 0.1751,
         0.3953, 0.12, 0.3082, 0.0627, 0.281, 0.0373, 0.2382, 0.0, 0.1603, 0.0079,
         0.0437, 0.0291, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        [0.0, 0.0, 0.0, 0.0161, 0.0536, 0.1072, 0.1694, 0.356, 0.2542, 0.349,
         0.2293, 0.3411, 0.1631, 0.2769, 0.1306, 0.2193, 0.166, 0.1378, 0.101, 0.0557,
         0.08, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    ]

    fig, ax = plt.subplots(figsize=(12, 8), dpi=100)

    for pos, col, vw, cw in zip(positions, colors, verizon_weights, comcast_weights):
        d_left = eval_kde(y_grid, kernel_centers, vw) * half_width
        d_right = eval_kde(y_grid, kernel_centers, cw) * half_width

        ax.fill_betweenx(
            y_grid, pos, pos - d_left,
            facecolor=col, edgecolor="black", alpha=0.3, linewidth=1.0
        )
        ax.fill_betweenx(
            y_grid, pos, pos + d_right,
            facecolor=col, edgecolor="black", alpha=0.6, linewidth=1.0
        )

    ax.set_xlim(-1.406, 7.406)
    ax.set_ylim(0.0, 1.0)
    ax.set_xticks(positions)
    ax.set_xticklabels(quarters)
    ax.set_yticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])

    ax.set_title("Quarterly Internet Traffic Distribution for ISPs", pad=7)
    ax.set_ylabel("Internet Traffic (GB)")

    legend_handles = [
        Line2D(
            [0], [0], marker="o", linestyle="None",
            markerfacecolor="black", markeredgecolor="none",
            alpha=0.6, markersize=12, label="Comcast"
        ),
        Line2D(
            [0], [0], marker="o", linestyle="None",
            markerfacecolor="black", markeredgecolor="none",
            alpha=0.3, markersize=12, label="Verizon"
        ),
    ]
    fig.legend(
        handles=legend_handles,
        loc="lower center",
        ncol=2,
        bbox_to_anchor=(0.5, 0.0095),
    )

    fig.tight_layout(rect=[0, 0.101, 1, 1])
    fig.savefig("render.png", dpi=100, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)


if __name__ == "__main__":
    main()
