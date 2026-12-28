import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from scipy.stats import gaussian_kde

# Sample internet traffic distributions (GB) by quarter and ISP
DATA = {
    'Q1': {
        'Verizon': [
            0.194, 0.197, 0.313, 0.322, 0.346, 0.350, 0.407, 0.457, 0.483, 0.491,
            0.492, 0.496, 0.499, 0.503, 0.504, 0.511, 0.568, 0.640, 0.663, 0.665,
            0.668, 0.676, 0.677, 0.679, 0.682, 0.682, 0.859, 0.859, 0.860, 0.860,
            0.860, 0.860, 0.860, 0.861, 0.861,
        ],
        'Comcast': [
            0.081, 0.086, 0.088, 0.091, 0.095, 0.103, 0.131, 0.185, 0.218, 0.232,
            0.239, 0.245, 0.250, 0.254, 0.258, 0.263, 0.267, 0.271, 0.277, 0.283,
            0.291, 0.300, 0.313, 0.329, 0.345, 0.360, 0.374, 0.391, 0.410, 0.428,
            0.444, 0.460, 0.477, 0.495, 0.591,
        ],
    },
    'Q2': {
        'Verizon': [
            0.443, 0.523, 0.569, 0.672, 0.690, 0.700, 0.764, 0.781, 0.787, 0.792,
            0.797, 0.801, 0.805, 0.826, 0.860, 0.868, 0.877, 0.905, 0.911, 0.937,
            0.941, 0.948, 0.948, 0.948, 0.949, 0.949, 0.949, 0.950, 0.950, 0.951,
            0.952, 0.953, 0.953, 0.953, 0.954,
        ],
        'Comcast': [
            0.076, 0.093, 0.108, 0.123, 0.143, 0.168, 0.197, 0.226, 0.250, 0.269,
            0.283, 0.294, 0.304, 0.314, 0.325, 0.337, 0.351, 0.368, 0.388, 0.409,
            0.430, 0.448, 0.464, 0.478, 0.490, 0.503, 0.516, 0.532, 0.556, 0.595,
            0.639, 0.690, 0.734, 0.747, 0.750,
        ],
    },
    'Q3': {
        'Verizon': [
            0.029, 0.126, 0.169, 0.187, 0.196, 0.203, 0.211, 0.220, 0.233, 0.248,
            0.265, 0.282, 0.300, 0.320, 0.340, 0.358, 0.373, 0.382, 0.387, 0.390,
            0.397, 0.443, 0.623, 0.630, 0.631, 0.631, 0.637, 0.655, 0.695, 0.731,
            0.757, 0.786, 0.800, 0.806, 0.806,
        ],
        'Comcast': [
            0.210, 0.214, 0.214, 0.216, 0.331, 0.337, 0.344, 0.488, 0.494, 0.495,
            0.498, 0.500, 0.501, 0.514, 0.626, 0.659, 0.663, 0.664, 0.664, 0.664,
            0.664, 0.664, 0.665, 0.665, 0.665, 0.666, 0.669, 0.676, 0.712, 0.836,
            0.840, 0.843, 0.853, 0.878, 0.955,
        ],
    },
    'Q4': {
        'Verizon': [
            0.085, 0.085, 0.087, 0.087, 0.089, 0.154, 0.247, 0.249, 0.249, 0.251,
            0.252, 0.253, 0.255, 0.317, 0.384, 0.394, 0.394, 0.395, 0.395, 0.397,
            0.398, 0.398, 0.398, 0.436, 0.542, 0.543, 0.543, 0.544, 0.545, 0.546,
            0.548, 0.644, 0.727, 0.729, 0.731,
        ],
        'Comcast': [
            0.115, 0.117, 0.120, 0.122, 0.125, 0.127, 0.127, 0.129, 0.132, 0.136,
            0.142, 0.186, 0.246, 0.267, 0.275, 0.278, 0.281, 0.283, 0.286, 0.291,
            0.298, 0.309, 0.330, 0.368, 0.406, 0.419, 0.432, 0.455, 0.474, 0.496,
            0.530, 0.564, 0.575, 0.628, 0.689,
        ],
    },
    'Year-End': {
        'Verizon': [
            0.078, 0.104, 0.120, 0.135, 0.151, 0.168, 0.185, 0.201, 0.218, 0.234,
            0.248, 0.261, 0.273, 0.283, 0.292, 0.300, 0.308, 0.316, 0.325, 0.337,
            0.355, 0.379, 0.408, 0.443, 0.476, 0.498, 0.512, 0.521, 0.528, 0.534,
            0.542, 0.557, 0.666, 0.733, 0.738,
        ],
        'Comcast': [
            0.099, 0.167, 0.191, 0.199, 0.204, 0.208, 0.212, 0.217, 0.222, 0.229,
            0.239, 0.253, 0.273, 0.296, 0.318, 0.334, 0.345, 0.353, 0.359, 0.365,
            0.373, 0.384, 0.400, 0.419, 0.445, 0.484, 0.514, 0.528, 0.534, 0.538,
            0.543, 0.553, 0.652, 0.660, 0.668,
        ],
    },
}


def main():
    quarters = list(DATA.keys())
    cmap = plt.get_cmap('Set1')
    y_grid = np.linspace(0.0, 1.0, 400)
    max_half_width = 0.266

    fig, ax = plt.subplots(figsize=(10.0, 6.6), dpi=120)
    fig.subplots_adjust(left=0.06, right=0.9783, top=0.953, bottom=0.1575)

    for i, q in enumerate(quarters):
        color = cmap(i)

        # Left half: Verizon (lighter alpha=0.3)
        kde_v = gaussian_kde(DATA[q]['Verizon'])
        dens_v = kde_v(y_grid)
        dens_v = dens_v / dens_v.max() * max_half_width
        ax.fill_betweenx(
            y_grid,
            i - dens_v,
            i,
            facecolor=color,
            edgecolor='black',
            alpha=0.3,
            linewidth=1.0,
        )

        # Right half: Comcast (darker alpha=0.6)
        kde_c = gaussian_kde(DATA[q]['Comcast'])
        dens_c = kde_c(y_grid)
        dens_c = dens_c / dens_c.max() * max_half_width
        ax.fill_betweenx(
            y_grid,
            i,
            i + dens_c,
            facecolor=color,
            edgecolor='black',
            alpha=0.6,
            linewidth=1.0,
        )

    ax.set_xlim(-0.935, 4.935)
    ax.set_ylim(0.0, 1.0)
    ax.set_xticks(range(len(quarters)))
    ax.set_xticklabels(quarters)
    ax.set_yticks(np.linspace(0.0, 1.0, 6))
    ax.set_ylabel('Internet Traffic (GB)', labelpad=3.2)
    ax.set_title('Quarterly Internet Traffic Distribution for ISPs', pad=6.2)

    ax.spines['left'].set_linewidth(1.2)
    ax.spines['bottom'].set_linewidth(1.2)
    ax.spines['top'].set_linewidth(0.8)
    ax.spines['right'].set_linewidth(0.8)

    legend_handles = [
        Line2D(
            [0], [0],
            marker='o',
            linestyle='None',
            markerfacecolor='black',
            markeredgecolor='none',
            markersize=10,
            alpha=0.6,
            label='Comcast',
        ),
        Line2D(
            [0], [0],
            marker='o',
            linestyle='None',
            markerfacecolor='black',
            markeredgecolor='none',
            markersize=10,
            alpha=0.3,
            label='Verizon',
        ),
    ]
    fig.legend(
        handles=legend_handles,
        loc='lower center',
        bbox_to_anchor=(0.493, 0.007),
        ncol=2,
        frameon=True,
        borderpad=0.35,
    )

    fig.savefig('render.png', dpi=120, bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    main()
