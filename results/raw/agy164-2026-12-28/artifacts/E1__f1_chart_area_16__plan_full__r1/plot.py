import matplotlib.pyplot as plt
import numpy as np

# Data
years = np.arange(2010, 2020)
temperature = np.array([
    23.0724, 29.1429, 14.7430, 20.7829, 17.6771,
    16.5909, 18.4647, 21.6542, 22.6759, 25.5210
])
humidity = np.array([
    56.7375, 67.4093, 48.1566, 75.1100, 41.0802,
    66.7985, 56.6889, 62.3379, 45.6105, 47.9193
])
pollution = np.array([
    90.0000, 97.9644, 52.0337, 78.4696, 95.0000,
    92.7385, 36.0133, 32.7658, 41.9317, 91.5299
])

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

ax.set_title('Environmental Trends Over Years', fontsize=16, y=1.05)
ax.set_xlabel('Years', fontsize=14)
ax.set_ylabel('Environmental Metrics', fontsize=14)

ax.set_xticks(years)
ax.set_yticks(np.arange(0, 151, 25))
ax.set_ylim(0, 150)

ax.legend(loc='upper right', fontsize=12, frameon=False)

ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.grid(True, linestyle='--', alpha=0.5)

plt.tight_layout()
plt.savefig('render.png', dpi=120, bbox_inches='tight')
plt.close(fig)
