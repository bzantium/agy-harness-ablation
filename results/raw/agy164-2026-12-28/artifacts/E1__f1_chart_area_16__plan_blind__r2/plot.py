import matplotlib.pyplot as plt
import numpy as np

# Data for Environmental Trends Over Years (2010-2019)
years = np.arange(2010, 2020)
temperature = [23.29, 29.40, 15.03, 21.02, 17.94, 16.84, 18.71, 21.89, 22.92, 25.86]
humidity = [56.63, 67.40, 48.12, 75.07, 41.09, 66.70, 56.65, 62.31, 45.58, 47.74]
pollution = [85.21, 97.85, 52.04, 78.64, 95.01, 92.86, 36.14, 32.72, 42.01, 91.43]

# Create stacked area chart
fig, ax = plt.subplots(figsize=(10, 6))

ax.stackplot(
    years,
    temperature,
    humidity,
    pollution,
    labels=["Temperature (°C)", "Humidity (%)", "Pollution (AQI)"],
    colors=["#ff9999", "#66b3ff", "#99ff99"],
    alpha=0.7,
)

# Titles and axis labels
ax.set_title("Environmental Trends Over Years", fontsize=16, pad=23)
ax.set_xlabel("Years", fontsize=14)
ax.set_ylabel("Environmental Metrics", fontsize=14)

# Ticks and limits
ax.set_xticks(years)
ax.set_ylim(0, 150)
ax.set_yticks(np.arange(0, 151, 25))

# Grid and spines
ax.grid(True, linestyle="--", alpha=0.5)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# Legend
ax.legend(loc="upper right", fontsize=12, frameon=False)

plt.tight_layout()
plt.savefig("render.png", dpi=120, bbox_inches="tight")
plt.close(fig)
