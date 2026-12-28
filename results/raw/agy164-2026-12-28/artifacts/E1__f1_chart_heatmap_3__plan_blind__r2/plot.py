import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter

# Labels
y_labels = ['ada', 'mistral', 'distilroberta', 'mpnet', 'MiniLM', 'qa-distilbert']
x_labels = ['ada', 'mis', 'dis', 'mpn', 'Min', 'qad']

# Upper triangle: Bottleneck Distance (Greens)
bottleneck = np.full((6, 6), np.nan)
bottleneck[0, 1] = 0.71422
bottleneck[0, 2] = 0.60397
bottleneck[0, 3] = 0.54672
bottleneck[0, 4] = 0.42351
bottleneck[0, 5] = 0.64613
bottleneck[1, 2] = 0.96110
bottleneck[1, 3] = 0.38488
bottleneck[1, 4] = 0.79337
bottleneck[1, 5] = 0.53211
bottleneck[2, 3] = 0.09041
bottleneck[2, 4] = 0.02209
bottleneck[2, 5] = 0.83389
bottleneck[3, 4] = 0.46215
bottleneck[3, 5] = 0.78230
bottleneck[4, 5] = 0.41974

# Lower triangle: Wasserstein Distance (Blues)
wasserstein = np.full((6, 6), np.nan)
wasserstein[1, 0] = 0.43850
wasserstein[2, 0] = 0.56964
wasserstein[2, 1] = 0.92543
wasserstein[3, 0] = 0.77751
wasserstein[3, 1] = 0.87317
wasserstein[3, 2] = 0.97626
wasserstein[4, 0] = 0.12178
wasserstein[4, 1] = 0.63893
wasserstein[4, 2] = 0.14624
wasserstein[4, 3] = 0.94413
wasserstein[5, 0] = 0.26420
wasserstein[5, 1] = 0.77391
wasserstein[5, 2] = 0.45720
wasserstein[5, 3] = 0.56964
wasserstein[5, 4] = 0.02061

# Exact canvas dimensions matching target.png (958 x 624 at 120 dpi)
W, H = 958, 624
DPI = 120

plt.rcParams.update({
    'font.family': 'DejaVu Sans',
    'font.size': 10,
    'axes.linewidth': 0.75,
})

fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor='white')

# Main heatmap axes (x: 124.5..688.0, y: 19.5..583.5)
ax = fig.add_axes([124.5 / W, (H - 583.5) / H, 563.5 / W, 564.0 / H])
ax.set_facecolor('white')

im_b = ax.pcolormesh(
    wasserstein,
    cmap='Blues',
    vmin=0.01893,
    vmax=0.97794,
    edgecolors='none',
    antialiased=True,
)
im_g = ax.pcolormesh(
    bottleneck,
    cmap='Greens',
    vmin=0.02044,
    vmax=0.96275,
    edgecolors='none',
    antialiased=True,
)
ax.set_xlim(0, 6)
ax.set_ylim(6, 0)

# Hide all spines on heatmap axes
for spine in ax.spines.values():
    spine.set_visible(False)

ax.set_xticks(np.arange(6) + 0.5)
ax.set_xticklabels(x_labels, fontsize=10, color='black')
ax.set_yticks(np.arange(6) + 0.5)
ax.set_yticklabels(y_labels, fontsize=10, color='black')
ax.tick_params(axis='x', which='both', length=3.2, width=0.65, pad=3.0, colors='black', top=False)
ax.tick_params(axis='y', which='both', length=3.2, width=0.65, pad=4.2, colors='black', right=False)

# Greens colorbar (Bottleneck Distance)
cax_g = fig.add_axes([705.2 / W, (H - 587.8) / H, 28.6 / W, 573.0 / H])
cb_g = fig.colorbar(im_g, cax=cax_g)
cb_g.set_ticks(np.arange(0.1, 0.95, 0.1))
cb_g.ax.yaxis.set_major_formatter(FormatStrFormatter('%.2f'))
cb_g.ax.tick_params(length=3.2, width=0.65, pad=3.8, labelsize=10, colors='black')
cb_g.set_label('Bottleneck Distance', fontsize=10, color='black', labelpad=8.5)
cb_g.outline.set_edgecolor('black')
cb_g.outline.set_linewidth(0.75)

# Blues colorbar (Wasserstein Distance)
cax_b = fig.add_axes([838.0 / W, (H - 590.8) / H, 28.8 / W, 579.0 / H])
cb_b = fig.colorbar(im_b, cax=cax_b)
cb_b.set_ticks(np.arange(0.1, 0.95, 0.1))
cb_b.ax.yaxis.set_major_formatter(FormatStrFormatter('%.2f'))
cb_b.ax.tick_params(length=3.2, width=0.65, pad=3.8, labelsize=10, colors='black')
cb_b.set_label('Wasserstein Distance', fontsize=10, color='black', labelpad=8.5)
cb_b.outline.set_edgecolor('black')
cb_b.outline.set_linewidth(0.75)

fig.savefig('render.png', dpi=DPI, facecolor='white')
plt.close(fig)
