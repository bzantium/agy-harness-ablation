import matplotlib.pyplot as plt
import matplotlib.ticker as mtick

# 5-number summaries (in percent, 0 to 100) for each method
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

colors = ["#75147c", "#0000f5", "#377e22", "#824920"]

dpi = 100
fig, ax = plt.subplots(figsize=(1068 / dpi, 585 / dpi), dpi=dpi)
fig.subplots_adjust(
    left=57 / 1068,
    right=1032 / 1068,
    bottom=65.5 / 585,
    top=(585 - 37) / 585,
)

bxp = ax.bxp(
    stats,
    vert=False,
    widths=0.445,
    showfliers=False,
    patch_artist=True,
    boxprops=dict(edgecolor="black", linewidth=2.4),
    medianprops=dict(color="black", linewidth=2.4),
    whiskerprops=dict(color="black", linewidth=1.0),
    capprops=dict(color="black", linewidth=1.0),
)

for patch, color in zip(bxp["boxes"], colors):
    patch.set_facecolor(color)

ax.set_xlim(0, 100)
ax.set_xticks([0, 20, 40, 60, 80, 100])
ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))

ax.set_title("Methods", fontsize=14.4, pad=7.2)
ax.set_xlabel(r"Prediction Accuracy $\nu_{D_1}$", fontsize=12.0, labelpad=2.5)
ax.tick_params(axis="x", labelsize=12.0, length=3.5, pad=4.5)
ax.tick_params(axis="y", labelsize=12.0, length=3.5, pad=5.0)

fig.savefig("render.png", dpi=dpi)
plt.close(fig)
