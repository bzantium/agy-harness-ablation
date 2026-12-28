import numpy as np
import matplotlib.pyplot as plt

# Generate data matching the environmental trends dataset
np.random.seed(1)
years = np.arange(2010, 2020)
temperature = np.random.uniform(15, 35, 10)
humidity = np.random.uniform(40, 80, 10)
pollution = np.random.uniform(30, 100, 10)

# Create stacked area chart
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

# Titles and axis labels
ax.set_title('Environmental Trends Over Years', fontsize=16, y=1.05)
ax.set_xlabel('Years', fontsize=14)
ax.set_ylabel('Environmental Metrics', fontsize=14)

# Ticks and limits
ax.set_xticks(years)
ax.set_yticks(np.arange(0, 151, 25))
ax.set_ylim(0, 150)
ax.tick_params(axis='both', labelsize=10)

# Legend, grid, and spines
ax.legend(loc='upper right', frameon=False, fontsize=12)
ax.grid(True, linestyle='--', alpha=0.5)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)

plt.tight_layout()
plt.savefig('render.png', bbox_inches='tight', dpi=120)
plt.close(fig)
