import numpy as np
import matplotlib.pyplot as plt

# Data for years 2010 to 2019
years = np.arange(2010, 2020)
temperature = np.array([23.07, 29.14, 14.74, 20.79, 17.68, 16.59, 18.47, 21.66, 22.68, 25.49])
humidity = np.array([56.77, 67.40, 48.16, 75.10, 41.07, 66.81, 56.69, 62.33, 45.60, 47.95])
pollution = np.array([85.00, 97.84, 52.02, 78.55, 95.00, 92.65, 36.00, 32.77, 41.93, 91.65])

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

ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)

ax.grid(True, linestyle='--', alpha=0.5)
ax.legend(loc='upper right', frameon=False, fontsize=12)

plt.tight_layout()
plt.savefig('render.png', dpi=120, bbox_inches='tight')
plt.close(fig)
