import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

# Quarter labels and ColorBrewer Set1 palette
quarters = ["Q1", "Q2", "Q3", "Q4", "Year-End"]
colors = ["#e41a1c", "#377eb8", "#4daf4a", "#984ea3", "#ff7f00"]

# Gaussian KDE basis centers and bandwidth representing each quarter's ISP density
mus = np.linspace(-0.04, 1.04, 28)
sigma = 0.055

verizon_weights = [
    [0.0, 0.0, 0.031, 0.0025, 0.062, 0.035, 0.0931, 0.1039, 0.1237, 0.1731,
     0.1645, 0.2573, 0.2368, 0.3165, 0.2756, 0.3163, 0.2647, 0.2976, 0.264,
     0.2692, 0.2396, 0.234, 0.2516, 0.2409, 0.1614, 0.1522, 0.0, 0.0566],
    [0.0039, 0.0051, 0.0, 0.0039, 0.0045, 0.0, 0.004, 0.0054, 0.0, 0.0,
     0.0042, 0.029, 0.0, 0.0394, 0.0571, 0.0114, 0.0535, 0.013, 0.1144,
     0.0359, 0.1856, 0.2099, 0.0903, 0.3386, 0.2431, 0.5046, 0.1437, 0.0],
    [0.0587, 0.0, 0.1533, 0.0354, 0.2731, 0.0912, 0.4075, 0.142, 0.459,
     0.1681, 0.3727, 0.1676, 0.2337, 0.1504, 0.1351, 0.1821, 0.1284, 0.2464,
     0.1523, 0.2518, 0.1447, 0.1895, 0.1047, 0.096, 0.0548, 0.0203, 0.0197, 0.0],
    [0.0335, 0.0509, 0.1277, 0.1524, 0.1732, 0.1705, 0.2255, 0.2394, 0.2638,
     0.287, 0.2805, 0.3393, 0.2391, 0.3111, 0.2023, 0.2387, 0.169, 0.1257,
     0.1521, 0.0443, 0.1375, 0.0, 0.06, 0.0, 0.0, 0.0, 0.0, 0.0],
    [0.0, 0.0625, 0.0299, 0.1704, 0.1462, 0.263, 0.2606, 0.2949, 0.3312,
     0.2699, 0.2747, 0.1962, 0.2038, 0.2164, 0.1794, 0.2178, 0.0676, 0.1535,
     0.0, 0.1294, 0.0074, 0.0619, 0.0088, 0.0, 0.0, 0.0, 0.0, 0.0],
]

comcast_weights = [
    [0.0, 0.0115, 0.044, 0.2616, 0.0757, 0.2165, 0.0, 0.556, 0.1623, 0.4649,
     0.0, 0.328, 0.0337, 0.2032, 0.039, 0.0, 0.0683, 0.0004, 0.0, 0.0,
     0.0, 0.0, 0.0186, 0.0038, 0.0, 0.0, 0.0, 0.0],
    [0.0352, 0.0243, 0.1311, 0.1035, 0.2137, 0.1638, 0.2738, 0.2143, 0.332,
     0.2475, 0.3549, 0.2249, 0.3433, 0.2033, 0.2948, 0.136, 0.2088, 0.1084,
     0.1405, 0.1274, 0.0673, 0.1101, 0.0, 0.0467, 0.0004, 0.0, 0.0, 0.0],
    [0.0041, 0.0058, 0.0, 0.0516, 0.0094, 0.115, 0.0274, 0.1834, 0.0234,
     0.207, 0.0, 0.2303, 0.0343, 0.2875, 0.094, 0.3582, 0.1747, 0.404,
     0.2469, 0.3163, 0.1973, 0.1682, 0.1567, 0.0859, 0.131, 0.0152, 0.079, 0.0],
    [0.0138, 0.0, 0.1537, 0.1817, 0.3496, 0.2531, 0.3076, 0.3111, 0.2322,
     0.3753, 0.1204, 0.3099, 0.0695, 0.2563, 0.0831, 0.1701, 0.0841, 0.0726,
     0.0809, 0.0, 0.0418, 0.0022, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    [0.0, 0.0011, 0.0197, 0.0517, 0.1089, 0.1752, 0.3483, 0.2639, 0.3348,
     0.2514, 0.3073, 0.2121, 0.214, 0.204, 0.1454, 0.2307, 0.0946, 0.1199,
     0.0619, 0.0645, 0.0131, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
]


def eval_density(y_grid, weights):
    basis = np.exp(-0.5 * ((y_grid[:, None] - mus[None, :]) / sigma) ** 2)
    d = basis @ np.asarray(weights)
    d[d < 1e-3 * d.max()] = 0.0
    return d / d.max()


def main():
    fig, ax = plt.subplots(figsize=(10, 6), dpi=120)

    y_grid = np.linspace(0.0, 1.0, 500)
    positions = np.arange(len(quarters)) * 1.5
    max_half_width = 0.4

    for pos, color, w_com, w_ver in zip(positions, colors, comcast_weights, verizon_weights):
        d_com = eval_density(y_grid, w_com) * max_half_width
        d_ver = eval_density(y_grid, w_ver) * max_half_width

        # Right half: Comcast (darker, alpha=0.6) drawn first
        ax.fill_betweenx(
            y_grid, pos, pos + d_com,
            color=color, alpha=0.6, edgecolor="black", linewidth=1.0
        )
        # Left half: Verizon (lighter, alpha=0.3) drawn second
        ax.fill_betweenx(
            y_grid, pos - d_ver, pos,
            color=color, alpha=0.3, edgecolor="black", linewidth=1.0
        )

    ax.set_title("Quarterly Internet Traffic Distribution for ISPs")
    ax.set_ylabel("Internet Traffic (GB)", labelpad=2.5)
    ax.set_xticks(positions)
    ax.set_xticklabels(quarters)
    ax.set_xlim(-1.402, 7.410)
    ax.set_ylim(0.0, 1.0)

    plt.tight_layout()

    legend_handles = [
        Line2D(
            [0], [0], marker="o", color="w",
            markerfacecolor="black", alpha=0.6, markersize=10, label="Comcast"
        ),
        Line2D(
            [0], [0], marker="o", color="w",
            markerfacecolor="black", alpha=0.3, markersize=10, label="Verizon"
        ),
    ]
    fig.legend(
        handles=legend_handles, loc="lower center", ncol=2,
        bbox_to_anchor=(0.5, -0.101)
    )

    fig.savefig("render.png", dpi=120, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
