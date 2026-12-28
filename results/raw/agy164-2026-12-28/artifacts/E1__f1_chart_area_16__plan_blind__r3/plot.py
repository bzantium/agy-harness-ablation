import numpy as np
import matplotlib.pyplot as plt

# Data (2010–2019)
years = np.arange(2010, 2020)
temperature = np.array([23.17, 29.29, 14.88, 20.90, 17.80, 16.71, 18.60, 21.78, 22.80, 25.64])
humidity = np.array([56.75, 67.35, 48.14, 75.10, 41.03, 66.86, 56.69, 62.33, 45.60, 47.96])
pollution = np.array([95.08, 97.43, 51.98, 78.65, 116.17, 92.57, 35.99, 32.75, 42.05, 91.63])

# Create figure and stacked area chart
fig, ax = plt.subplots(figsize=(10, 6), dpi=120)

ax.stackplot(
    years,
    temperature,
    humidity,
    pollution,
    labels=['Temperature (°C)', 'Humidity (%)', 'Pollution (AQI)'],
    colors=['#ff9999', '#66b3ff', '#99ff99'],
    alpha=0.7,
)

# Titles, labels, and axis limits/ticks
ax.set_title('Environmental Trends Over Years', fontsize=16, pad=23.5)
ax.set_xlabel('Years', fontsize=14)
ax.set_ylabel('Environmental Metrics', fontsize=14)

ax.set_ylim(0, 150)
ax.set_yticks(np.arange(0, 151, 25))
ax.set_xticks(years)

ax.tick_params(axis='x', length=3.0, width=0.6, pad=2.5)
ax.tick_params(axis='y', length=3.0, width=0.6, pad=3.5)

# Legend, grid, and spines
ax.legend(loc='upper right', fontsize=12, frameon=False)
ax.grid(True, linestyle='--', alpha=0.5)

ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['left'].set_linewidth(0.6)
ax.spines['bottom'].set_linewidth(0.6)

plt.tight_layout()
plt.savefig('render.png', dpi=120, bbox_inches='tight')
plt.close(fig)
