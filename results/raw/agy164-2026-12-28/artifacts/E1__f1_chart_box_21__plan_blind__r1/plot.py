import matplotlib.pyplot as plt
import matplotlib.ticker as mtick

# Configure typography to match target chart (DejaVu Sans + DejaVu Sans mathtext)
plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["mathtext.fontset"] = "dejavusans"
plt.rcParams["axes.linewidth"] = 1.0

# Five-number summaries (in percent, 0-100) from bottom to top: NBP, SSP, IBP, BG
stats = [
    {
        "label": "NBP",
        "whislo": 40.46,
        "q1": 49.74,
        "med": 58.26,
        "q3": 68.97,
        "whishi": 78.36,
    },
    {
        "label": "SSP",
        "whislo": 50.46,
        "q1": 58.36,
        "med": 67.64,
        "q3": 77.54,
        "whishi": 84.67,
    },
    {
        "label": "IBP",
        "whislo": 70.21,
        "q1": 75.90,
        "med": 81.49,
        "q3": 84.56,
        "whishi": 89.95,
    },
    {
        "label": "BG",
        "whislo": 60.15,
        "q1": 67.18,
        "med": 76.31,
        "q3": 83.90,
        "whishi": 94.56,
    },
]

# Exact face colors (bottom to top: NBP=purple, SSP=blue, IBP=green, BG=brown)
colors = ["#75147c", "#0000f5", "#377e22", "#824920"]

fig, ax = plt.subplots(figsize=(10.68, 5.85), dpi=100)
fig.subplots_adjust(
    left=57.0 / 1068.0,
    right=1032.0 / 1068.0,
    bottom=1.0 - 519.5 / 585.0,
    top=1.0 - 37.0 / 585.0,
)

bp = ax.bxp(
    stats,
    vert=False,
    widths=0.45,
    patch_artist=True,
    showfliers=False,
    boxprops={"edgecolor": "black", "linewidth": 2.2},
    medianprops={"color": "black", "linewidth": 2.2},
    whiskerprops={"color": "black", "linewidth": 1.1},
    capprops={"color": "black", "linewidth": 1.1},
)

for patch, color in zip(bp["boxes"], colors):
    patch.set_facecolor(color)

# Axes limits and ticks
ax.set_xlim(0, 100)
ax.set_ylim(0.5, 4.5)
ax.set_xticks([0, 20, 40, 60, 80, 100])
ax.xaxis.set_major_formatter(mtick.PercentFormatter(xmax=100, decimals=0))

# Tick styling
ax.tick_params(axis="x", which="major", labelsize=12.4, length=3.5, width=1.0, pad=4.5)
ax.tick_params(axis="y", which="major", labelsize=12.2, length=3.5, width=1.0, pad=4.5)

# Labels and title
ax.set_title("Methods", fontsize=14.6, pad=7.2)
ax.set_xlabel(r"Prediction Accuracy $\nu_{D_1}$", fontsize=12.0, labelpad=2.5)

fig.savefig("render.png", dpi=100, facecolor="white")
plt.close(fig)
