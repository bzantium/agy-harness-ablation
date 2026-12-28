import matplotlib.pyplot as plt
import numpy as np

# Data
years = np.arange(2010, 2020)
temperature = np.array([23.053, 29.170, 14.766, 20.785, 17.691, 16.593, 18.465, 21.654, 22.681, 25.507])
humidity = np.array([56.709, 67.441, 48.168, 75.149, 41.116, 66.793, 56.703, 62.363, 45.632, 47.929])
pollution = np.array([80.238, 98.197, 52.037, 78.228, 95.193, 92.929, 36.075, 32.742, 41.852, 91.427])

# Create figure and axis
fig, ax = plt.subplots(figsize=(10, 6), dpi=120)

# Stacked area chart
ax.stackplot(
    years,
    temperature,
    humidity,
    pollution,
    labels=['Temperature (°C)', 'Humidity (%)', 'Pollution (AQI)'],
    colors=['#ff9999', '#66b3ff', '#99ff99'],
    alpha=0.7,
)

# Title and axis labels
ax.set_title('Environmental Trends Over Years', fontsize=16, y=1.05)
ax.set_xlabel('Years', fontsize=14)
ax.set_ylabel('Environmental Metrics', fontsize=14)

# Axis ticks and limits
ax.set_xticks(years)
ax.set_yticks(np.arange(0, 151, 25))
ax.set_ylim(0, 150)

# Grid and spines
ax.grid(True, linestyle='--', alpha=0.5)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)

# Legend
ax.legend(loc='upper right', fontsize=12, frameon=False)

# Layout and save
plt.tight_layout()
plt.savefig('render.png', dpi=120, bbox_inches='tight')
plt.close(fig)
