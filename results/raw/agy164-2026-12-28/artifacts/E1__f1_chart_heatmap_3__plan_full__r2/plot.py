import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter


def main():
    # Exact figure dimensions matching target.png (958 x 624 at 120 DPI)
    fig_w_px, fig_h_px = 958, 624
    dpi = 120

    # Upper triangle: Bottleneck Distance (Greens colormap)
    bottleneck = np.array([
        [np.nan, 0.7149, 0.6044, 0.5491, 0.4239, 0.6486],
        [np.nan, np.nan, 0.9636, 0.3833, 0.7923, 0.5307],
        [np.nan, np.nan, np.nan, 0.0923, 0.0204, 0.8365],
        [np.nan, np.nan, np.nan, np.nan, 0.4607, 0.7812],
        [np.nan, np.nan, np.nan, np.nan, np.nan, 0.4202],
        [np.nan, np.nan, np.nan, np.nan, np.nan, np.nan],
    ])

    # Lower triangle: Wasserstein Distance (Blues colormap)
    wasserstein = np.array([
        [np.nan, np.nan, np.nan, np.nan, np.nan, np.nan],
        [0.4370, np.nan, np.nan, np.nan, np.nan, np.nan],
        [0.5682, 0.9244, np.nan, np.nan, np.nan, np.nan],
        [0.7782, 0.8719, 0.9788, np.nan, np.nan, np.nan],
        [0.1220, 0.6395, 0.1483, 0.9431, np.nan, np.nan],
        [0.2645, 0.7744, 0.4557, 0.5682, 0.0189, np.nan],
    ])

    x_labels = ['ada', 'mis', 'dis', 'mpn', 'Min', 'qad']
    y_labels = ['ada', 'mistral', 'distilroberta', 'mpnet', 'MiniLM', 'qa-distilbert']

    cmap_greens = mpl.colormaps['Greens'].copy()
    cmap_greens.set_bad(alpha=0.0)

    cmap_blues = mpl.colormaps['Blues'].copy()
    cmap_blues.set_bad(alpha=0.0)

    fig = plt.figure(figsize=(fig_w_px / dpi, fig_h_px / dpi), dpi=dpi, facecolor='white')

    # Main heatmap axes
    ax = fig.add_axes([
        124.0 / fig_w_px,
        (fig_h_px - 583.0) / fig_h_px,
        563.5 / fig_w_px,
        563.5 / fig_h_px,
    ])
    ax.set_facecolor('white')

    # Plot lower (Wasserstein / Blues) and upper (Bottleneck / Greens) triangles
    im_blue = ax.imshow(
        wasserstein,
        cmap=cmap_blues,
        vmin=0.0189,
        vmax=0.9788,
        interpolation='nearest',
        aspect='equal',
    )
    im_green = ax.imshow(
        bottleneck,
        cmap=cmap_greens,
        vmin=0.0204,
        vmax=0.9636,
        interpolation='nearest',
        aspect='equal',
    )

    # Ticks and labels
    ax.set_xticks(np.arange(len(x_labels)))
    ax.set_xticklabels(x_labels, fontsize=10)
    ax.set_yticks(np.arange(len(y_labels)))
    ax.set_yticklabels(y_labels, fontsize=10)

    ax.tick_params(axis='x', which='major', length=3.5, width=0.8, pad=2.5, direction='out')
    ax.tick_params(axis='y', which='major', length=3.5, width=0.8, pad=3.5, direction='out')

    # Hide all heatmap spines
    for spine in ax.spines.values():
        spine.set_visible(False)

    # Green colorbar (Bottleneck Distance)
    cax_green = fig.add_axes([
        705.0 / fig_w_px,
        (fig_h_px - 588.0) / fig_h_px,
        29.0 / fig_w_px,
        573.0 / fig_h_px,
    ])
    cbar_green = fig.colorbar(im_green, cax=cax_green, format=FormatStrFormatter('%.2f'))
    cbar_green.set_ticks(np.arange(0.1, 0.95, 0.1))
    cbar_green.set_label('Bottleneck Distance', fontsize=10, labelpad=8.0)
    cbar_green.ax.tick_params(labelsize=10, length=3.5, width=0.8, pad=3.5)
    cbar_green.outline.set_linewidth(0.8)

    # Blue colorbar (Wasserstein Distance)
    cax_blue = fig.add_axes([
        838.0 / fig_w_px,
        (fig_h_px - 591.0) / fig_h_px,
        29.0 / fig_w_px,
        580.0 / fig_h_px,
    ])
    cbar_blue = fig.colorbar(im_blue, cax=cax_blue, format=FormatStrFormatter('%.2f'))
    cbar_blue.set_ticks(np.arange(0.1, 0.95, 0.1))
    cbar_blue.set_label('Wasserstein Distance', fontsize=10, labelpad=8.0)
    cbar_blue.ax.tick_params(labelsize=10, length=3.5, width=0.8, pad=3.5)
    cbar_blue.outline.set_linewidth(0.8)

    fig.savefig('render.png', dpi=dpi, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    main()
