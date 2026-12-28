import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from scipy.stats import gaussian_kde


def evaluate_kde(y_grid, knots, weights, sigma=0.055):
    """Evaluate a weighted Gaussian KDE on y_grid, normalized to unit peak on [0, 1]."""
    weights = np.asarray(weights, dtype=float)
    mask = weights > 0
    k = knots[mask]
    w = weights[mask]
    wn = w / w.sum()
    mean_w = np.sum(wn * k)
    var_w = np.sum(wn * (k - mean_w) ** 2) / (1.0 - np.sum(wn ** 2))
    kde = gaussian_kde(k, weights=w, bw_method=sigma / np.sqrt(var_w))
    density = kde(y_grid)
    in_range = (y_grid >= 0.0) & (y_grid <= 1.0)
    return density / density[in_range].max()


def main():
    quarters = ['Q1', 'Q2', 'Q3', 'Q4', 'Year-End']
    positions = np.arange(len(quarters))
    colors = [plt.cm.Set1(i) for i in range(len(quarters))]

    knots = np.linspace(-0.08, 1.08, 22)
    y_grid = np.linspace(-0.2, 1.2, 800)
    max_half_width = 0.2661

    # Weighted KDE parameters for each (quarter, ISP) distribution
    distributions = {
        ('Q1', 'Comcast'): [
            0.0, 0.0, 0.108, 0.5449, 0.2847, 0.3982, 1.0, 0.7668, 0.4735,
            0.4197, 0.3474, 0.1171, 0.0636, 0.0465, 0.0, 0.0, 0.0, 0.0,
            0.0, 0.0, 0.0, 0.0,
        ],
        ('Q1', 'Verizon'): [
            0.1186, 0.0, 0.0085, 0.118, 0.1279, 0.2728, 0.3628, 0.4984,
            0.6201, 0.822, 0.9407, 1.0, 0.9499, 0.9336, 0.9009, 0.8198,
            0.7813, 0.8289, 0.6231, 0.3188, 0.0801, 0.0185,
        ],
        ('Q2', 'Comcast'): [
            0.0449, 0.0672, 0.2952, 0.4698, 0.6363, 0.7494, 0.889, 0.9688,
            1.0, 0.916, 0.9137, 0.7176, 0.5963, 0.43, 0.4499, 0.294, 0.259,
            0.0429, 0.0575, 0.0, 0.0, 0.0,
        ],
        ('Q2', 'Verizon'): [
            0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0482, 0.0166, 0.0823,
            0.1321, 0.0332, 0.1655, 0.1425, 0.3768, 0.4807, 0.4665, 0.9001,
            1.0, 0.079, 0.0,
        ],
        ('Q3', 'Comcast'): [
            0.154, 0.0, 0.0, 0.0937, 0.1689, 0.2609, 0.3505, 0.3274, 0.3369,
            0.4017, 0.5223, 0.6834, 0.817, 1.0, 0.9472, 0.7301, 0.5112,
            0.4003, 0.283, 0.1685, 0.0716, 0.0,
        ],
        ('Q3', 'Verizon'): [
            0.055, 0.1286, 0.2398, 0.4368, 0.6314, 0.864, 1.0, 0.9993,
            0.9027, 0.706, 0.572, 0.4613, 0.5621, 0.614, 0.7163, 0.6097,
            0.5306, 0.3412, 0.2033, 0.0637, 0.0377, 0.0,
        ],
        ('Q4', 'Comcast'): [
            0.0144, 0.0, 0.298, 0.7941, 1.0, 0.9418, 0.9484, 0.9666, 0.7218,
            0.6433, 0.5008, 0.5371, 0.2931, 0.3381, 0.0721, 0.1225, 0.0039,
            0.0, 0.0, 0.0, 0.0, 0.0,
        ],
        ('Q4', 'Verizon'): [
            0.0645, 0.0755, 0.3608, 0.509, 0.5638, 0.6725, 0.8339, 0.865,
            1.0, 0.9439, 0.8854, 0.7481, 0.6384, 0.4338, 0.3826, 0.2317,
            0.2047, 0.0048, 0.0453, 0.0, 0.0, 0.0,
        ],
        ('Year-End', 'Comcast'): [
            0.0268, 0.0, 0.0096, 0.2135, 0.4269, 1.0, 0.9489, 0.9483,
            0.8672, 0.7044, 0.6244, 0.5697, 0.5407, 0.2585, 0.2588, 0.0572,
            0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
        ],
        ('Year-End', 'Verizon'): [
            0.0, 0.0731, 0.1839, 0.4509, 0.6812, 0.8841, 0.9839, 1.0,
            0.7913, 0.6752, 0.6495, 0.6752, 0.4528, 0.3047, 0.2031, 0.2096,
            0.104, 0.0128, 0.0306, 0.0, 0.0, 0.0,
        ],
    }

    fig, ax = plt.subplots(figsize=(10, 6))

    for pos, quarter, color in zip(positions, quarters, colors):
        right_w = evaluate_kde(y_grid, knots, distributions[(quarter, 'Comcast')]) * max_half_width
        left_w = evaluate_kde(y_grid, knots, distributions[(quarter, 'Verizon')]) * max_half_width

        # Right half: Comcast (darker, alpha=0.6)
        ax.fill_betweenx(
            y_grid, pos, pos + right_w,
            facecolor=color, edgecolor='black', linewidth=1.0, alpha=0.6
        )
        # Left half: Verizon (lighter, alpha=0.3)
        ax.fill_betweenx(
            y_grid, pos - left_w, pos,
            facecolor=color, edgecolor='black', linewidth=1.0, alpha=0.3
        )

    ax.set_xlim(-0.934, 4.934)
    ax.set_ylim(0.0, 1.0)
    ax.set_xticks(positions)
    ax.set_xticklabels(quarters)
    ax.set_yticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_ylabel('Internet Traffic (GB)')
    ax.set_title('Quarterly Internet Traffic Distribution for ISPs')

    ax.spines['bottom'].set_linewidth(1.2)
    ax.spines['left'].set_linewidth(1.2)

    plt.tight_layout()

    legend_handles = [
        Line2D([0], [0], marker='o', color='w', markerfacecolor='black',
               alpha=0.6, markersize=10, label='Comcast'),
        Line2D([0], [0], marker='o', color='w', markerfacecolor='black',
               alpha=0.3, markersize=10, label='Verizon'),
    ]
    fig.legend(
        handles=legend_handles,
        loc='lower center',
        ncol=2,
        bbox_to_anchor=(0.5, -0.102),
    )

    fig.savefig('render.png', dpi=120, bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    main()
