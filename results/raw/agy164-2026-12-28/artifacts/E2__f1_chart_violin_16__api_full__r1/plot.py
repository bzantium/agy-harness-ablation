import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D


def main():
    categories = ["Q1", "Q2", "Q3", "Q4", "Year-End"]
    positions = np.arange(len(categories), dtype=float)

    # Gaussian KDE basis centers and bandwidth representing each half-violin distribution
    grid = np.linspace(-0.04, 1.04, 28)
    bandwidth = 0.06

    # Non-negative KDE weights (normalized so each half-violin peaks at max_half_width)
    # Left halves = Verizon (alpha=0.3), Right halves = Comcast (alpha=0.6)
    verizon_weights = [
        [0.0106, 0.0128, 0.0075, 0.0176, 0.0388, 0.0462, 0.0698, 0.1011, 0.1164, 0.1420,
         0.1706, 0.2070, 0.2487, 0.2648, 0.2764, 0.2764, 0.2540, 0.2575, 0.2592, 0.2375,
         0.2197, 0.2128, 0.2297, 0.2287, 0.1677, 0.0951, 0.0462, 0.0097],
        [0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000,
         0.0000, 0.0000, 0.0140, 0.0363, 0.0528, 0.0210, 0.0055, 0.0739, 0.0430, 0.0566,
         0.1796, 0.1579, 0.1587, 0.1769, 0.3134, 0.5241, 0.0660, 0.0000],
        [0.0265, 0.0423, 0.0721, 0.1084, 0.1531, 0.1960, 0.2405, 0.2816, 0.2833, 0.2738,
         0.2599, 0.2120, 0.1725, 0.1587, 0.1170, 0.1357, 0.1695, 0.1615, 0.2035, 0.1886,
         0.1607, 0.1570, 0.1083, 0.0757, 0.0511, 0.0184, 0.0056, 0.0022],
        [0.0146, 0.0502, 0.1109, 0.1534, 0.1500, 0.1570, 0.1994, 0.2302, 0.2379, 0.2534,
         0.2824, 0.2822, 0.2592, 0.2446, 0.2228, 0.1951, 0.1625, 0.1262, 0.1016, 0.0930,
         0.0699, 0.0442, 0.0300, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000],
        [0.0072, 0.0302, 0.0582, 0.1122, 0.1746, 0.2136, 0.2508, 0.2794, 0.2894, 0.2779,
         0.2295, 0.1884, 0.1797, 0.1908, 0.1949, 0.1637, 0.1144, 0.0704, 0.0647, 0.0672,
         0.0366, 0.0536, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000],
    ]

    comcast_weights = [
        [0.0000, 0.0000, 0.0065, 0.2679, 0.1340, 0.0636, 0.1091, 0.3602, 0.4000, 0.1931,
         0.1755, 0.1563, 0.1285, 0.1457, 0.0372, 0.0010, 0.0477, 0.0073, 0.0000, 0.0000,
         0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000],
        [0.0120, 0.0411, 0.0884, 0.1271, 0.1609, 0.1859, 0.2097, 0.2403, 0.2574, 0.2795,
         0.2788, 0.2544, 0.2611, 0.2498, 0.2112, 0.1765, 0.1450, 0.1251, 0.1173, 0.1086,
         0.0882, 0.0616, 0.0349, 0.0132, 0.0038, 0.0026, 0.0018, 0.0007],
        [0.0000, 0.0003, 0.0095, 0.0243, 0.0415, 0.0578, 0.0819, 0.1029, 0.1021, 0.0991,
         0.0943, 0.1063, 0.1355, 0.1551, 0.1916, 0.2255, 0.2522, 0.2968, 0.2976, 0.2510,
         0.1978, 0.1500, 0.1259, 0.1101, 0.0796, 0.0540, 0.0390, 0.0131],
        [0.0000, 0.0022, 0.0993, 0.2193, 0.2778, 0.2887, 0.2528, 0.2599, 0.2882, 0.2562,
         0.2114, 0.1786, 0.1585, 0.1486, 0.1493, 0.1102, 0.0856, 0.0928, 0.0227, 0.0472,
         0.0104, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000],
        [0.0000, 0.0000, 0.0000, 0.0568, 0.0788, 0.1528, 0.3308, 0.2866, 0.2365, 0.2974,
         0.2477, 0.2018, 0.2054, 0.1625, 0.1566, 0.1867, 0.1330, 0.0469, 0.0984, 0.0464,
         0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000, 0.0000],
    ]

    y = np.linspace(0.0, 1.0, 400)
    basis = np.exp(-0.5 * ((y[:, None] - grid[None, :]) / bandwidth) ** 2)
    max_half_width = 0.2655

    cmap = plt.get_cmap("Set1")

    fig, ax = plt.subplots(figsize=(10, 6), dpi=120)

    for i, pos in enumerate(positions):
        color = cmap(i)

        d_left = basis @ np.asarray(verizon_weights[i])
        d_left = d_left / d_left.max() * max_half_width

        d_right = basis @ np.asarray(comcast_weights[i])
        d_right = d_right / d_right.max() * max_half_width

        ax.fill_betweenx(
            y,
            pos - d_left,
            pos,
            facecolor=color,
            edgecolor="black",
            alpha=0.3,
            linewidth=1.0,
        )
        ax.fill_betweenx(
            y,
            pos,
            pos + d_right,
            facecolor=color,
            edgecolor="black",
            alpha=0.6,
            linewidth=1.0,
        )

    ax.set_xlim(-0.934, 4.934)
    ax.set_ylim(0.0, 1.0)
    ax.set_xticks(positions)
    ax.set_xticklabels(categories)
    ax.set_ylabel("Internet Traffic (GB)", labelpad=2.5)
    ax.set_title("Quarterly Internet Traffic Distribution for ISPs")

    plt.tight_layout()

    legend_handles = [
        Line2D(
            [0],
            [0],
            marker="o",
            color="w",
            markerfacecolor="black",
            alpha=0.6,
            markersize=10,
            label="Comcast",
        ),
        Line2D(
            [0],
            [0],
            marker="o",
            color="w",
            markerfacecolor="black",
            alpha=0.3,
            markersize=10,
            label="Verizon",
        ),
    ]
    fig.legend(
        handles=legend_handles,
        loc="lower center",
        bbox_to_anchor=(0.5, -0.101),
        ncol=2,
    )

    fig.savefig("render.png", dpi=120, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
