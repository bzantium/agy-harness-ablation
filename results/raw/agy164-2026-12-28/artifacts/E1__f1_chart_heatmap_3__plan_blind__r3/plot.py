import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter

# Model labels: full names on y-axis, 3-letter abbreviations on x-axis
y_labels = ['ada', 'mistral', 'distilroberta', 'mpnet', 'MiniLM', 'qa-distilbert']
x_labels = ['ada', 'mis', 'dis', 'mpn', 'Min', 'qad']

# Upper triangle: Bottleneck Distance (Greens colormap)
# Lower triangle: Wasserstein Distance (Blues colormap)
# Diagonal: masked (NaN -> white background)
bottleneck = np.array([
    [np.nan, 0.715, 0.604, 0.545, 0.424, 0.645],
    [np.nan, np.nan, 0.964, 0.383, 0.792, 0.531],
    [np.nan, np.nan, np.nan, 0.089, 0.0204, 0.833],
    [np.nan, np.nan, np.nan, np.nan, 0.461, 0.781],
    [np.nan, np.nan, np.nan, np.nan, np.nan, 0.416],
    [np.nan, np.nan, np.nan, np.nan, np.nan, np.nan],
])

wasserstein = np.array([
    [np.nan, np.nan, np.nan, np.nan, np.nan, np.nan],
    [0.437, np.nan, np.nan, np.nan, np.nan, np.nan],
    [0.568, 0.925, np.nan, np.nan, np.nan, np.nan],
    [0.778, 0.872, 0.979, np.nan, np.nan, np.nan],
    [0.118, 0.640, 0.141, 0.943, np.nan, np.nan],
    [0.264, 0.774, 0.456, 0.568, 0.0189, np.nan],
])

# Create figure matching target dimensions (958 x 624 at 100 dpi)
W, H = 958.0, 624.0
fig = plt.figure(figsize=(W / 100.0, H / 100.0), dpi=100, facecolor='white')

# Main heatmap axes and two colorbar axes
ax = fig.add_axes([124.5 / W, (H - 583.8) / H, 563.3 / W, 564.2 / H])
cax1 = fig.add_axes([704.8 / W, (H - 588.0) / H, 29.0 / W, 574.0 / H])
cax2 = fig.add_axes([837.5 / W, (H - 591.0) / H, 29.0 / W, 580.0 / H])

# Plot upper triangle (Bottleneck Distance, Greens) and lower triangle (Wasserstein Distance, Blues)
im_upper = ax.imshow(
    bottleneck,
    cmap='Greens',
    vmin=0.0204,
    vmax=0.9636,
    interpolation='nearest',
    aspect='auto',
)
im_lower = ax.imshow(
    wasserstein,
    cmap='Blues',
    vmin=0.0189,
    vmax=0.9788,
    interpolation='nearest',
    aspect='auto',
)

# Hide all spines on the heatmap axes
for spine in ax.spines.values():
    spine.set_visible(False)

# Configure heatmap ticks and labels
ax.set_xticks(np.arange(len(x_labels)))
ax.set_xticklabels(x_labels, fontsize=12, fontfamily='DejaVu Sans')
ax.set_yticks(np.arange(len(y_labels)))
ax.set_yticklabels(y_labels, fontsize=12, fontfamily='DejaVu Sans')
ax.tick_params(
    axis='x',
    which='major',
    length=3.5,
    width=0.8,
    pad=4.2,
    direction='out',
    top=False,
)
ax.tick_params(
    axis='y',
    which='major',
    length=3.5,
    width=0.8,
    pad=5.8,
    direction='out',
    right=False,
)

# Colorbar 1: Bottleneck Distance (Greens)
cb1 = fig.colorbar(im_upper, cax=cax1, format=FormatStrFormatter('%.2f'))
cb1.set_ticks(np.arange(0.10, 0.95, 0.10))
cb1.ax.tick_params(labelsize=12, length=3.5, width=0.8, pad=5.2)
cb1.set_label('Bottleneck Distance', fontsize=12, fontfamily='DejaVu Sans', labelpad=10.0)

# Colorbar 2: Wasserstein Distance (Blues)
cb2 = fig.colorbar(im_lower, cax=cax2, format=FormatStrFormatter('%.2f'))
cb2.set_ticks(np.arange(0.10, 0.95, 0.10))
cb2.ax.tick_params(labelsize=12, length=3.5, width=0.8, pad=5.5)
cb2.set_label('Wasserstein Distance', fontsize=12, fontfamily='DejaVu Sans', labelpad=10.0)

fig.savefig('render.png', dpi=100, facecolor='white')
plt.close(fig)
