import matplotlib.pyplot as plt
import numpy as np

# Data
years = np.arange(2010, 2020)
temperature = np.array([
    23.205, 29.316, 14.935, 20.938, 17.853,
    16.754, 18.615, 21.803, 22.822, 25.656,
])
humidity = np.array([
    56.634, 67.353, 48.088, 75.049, 41.063,
    66.685, 56.637, 62.303, 45.606, 47.836,
])
pollution = np.array([
    95.000, 98.139, 51.983, 78.059, 98.000,
    93.005, 36.121, 32.692, 41.684, 91.108,
])

# Create figure
fig, ax = plt.subplots(figsize=(10, 6), dpi=120)

ax.stackplot(
    years,
    temperature,
    humidity,
    pollution,
    labels=["Temperature (°C)", "Humidity (%)", "Pollution (AQI)"],
    colors=["#ff9999", "#66b3ff", "#99ff99"],
    alpha=0.7,
)

# Titles and labels
ax.set_title("Environmental Trends Over Years", fontsize=16, y=1.05)
ax.set_xlabel("Years", fontsize=14)
ax.set_ylabel("Environmental Metrics", fontsize=14)

# Axes ticks and limits
ax.set_xticks(years)
ax.set_yticks(np.arange(0, 151, 25))
ax.set_ylim(0, 150)
ax.tick_params(axis="both", labelsize=10)

# Grid and spines
ax.grid(True, linestyle="--", alpha=0.5)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# Legend
ax.legend(loc="upper right", frameon=False, fontsize=12)

plt.tight_layout()
plt.savefig("render.png", dpi=120, bbox_inches="tight")
plt.close(fig)
