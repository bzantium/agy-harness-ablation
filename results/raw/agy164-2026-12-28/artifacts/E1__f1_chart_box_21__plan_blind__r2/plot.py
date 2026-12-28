import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    plt.rcParams['font.family'] = 'DejaVu Sans'
    plt.rcParams['mathtext.fontset'] = 'dejavusans'

    # Exact canvas dimensions of target.png: 1068 x 585 px
    dpi = 100
    fig = plt.figure(figsize=(1068 / dpi, 585 / dpi), dpi=dpi, facecolor='white')

    # Exact axes bounding box matching target.png spines:
    # left=57, right=1032, top=36.8, bottom=519.3 (in 1068 x 585 image coordinates)
    ax = fig.add_axes([57.0 / 1068.0, (585.0 - 519.3) / 585.0, 975.0 / 1068.0, (519.3 - 36.8) / 585.0])
    ax.set_facecolor('white')

    # Boxplot summary statistics (bottom to top: NBP, SSP, IBP, BG)
    stats = [
        {'label': 'NBP', 'whislo': 40.46, 'q1': 49.74, 'med': 58.26, 'q3': 68.97, 'whishi': 78.36},
        {'label': 'SSP', 'whislo': 50.46, 'q1': 58.36, 'med': 67.64, 'q3': 77.54, 'whishi': 84.67},
        {'label': 'IBP', 'whislo': 70.21, 'q1': 75.90, 'med': 81.49, 'q3': 84.56, 'whishi': 89.95},
        {'label': 'BG',  'whislo': 60.15, 'q1': 67.18, 'med': 76.31, 'q3': 83.90, 'whishi': 94.56},
    ]
    colors = ['#75147c', '#0000f5', '#377e22', '#824920']

    bp = ax.bxp(
        stats,
        positions=[1, 2, 3, 4],
        widths=0.45,
        capwidths=0.235,
        vert=False,
        patch_artist=True,
        showfliers=False,
        boxprops={'edgecolor': 'black', 'linewidth': 2.4},
        medianprops={'color': 'black', 'linewidth': 2.4},
        whiskerprops={'color': 'black', 'linewidth': 0.8},
        capprops={'color': 'black', 'linewidth': 0.8},
    )

    for patch, color in zip(bp['boxes'], colors):
        patch.set_facecolor(color)

    # Axes limits and ticks
    ax.set_xlim(0, 100)
    ax.set_ylim(0.5, 4.5)

    xticks = [0, 20, 40, 60, 80, 100]
    ax.set_xticks(xticks)
    ax.set_xticklabels([f'{x}%' for x in xticks], fontsize=12.4)
    ax.set_yticks([1, 2, 3, 4])
    ax.set_yticklabels(['NBP', 'SSP', 'IBP', 'BG'], fontsize=12.4)

    ax.tick_params(axis='x', which='major', direction='out', length=3.8, width=0.8, pad=3.8)
    ax.tick_params(axis='y', which='major', direction='out', length=4.0, width=0.8, pad=3.8)

    for spine in ax.spines.values():
        spine.set_color('black')
        spine.set_linewidth(0.8)

    # Title and X-axis label
    ax.set_title('Methods', fontsize=14.5, pad=7.0)
    ax.set_xlabel(r'Prediction Accuracy $\nu_{D_1}$', fontsize=12.0, labelpad=2.8)

    fig.savefig('render.png', dpi=dpi, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    main()
