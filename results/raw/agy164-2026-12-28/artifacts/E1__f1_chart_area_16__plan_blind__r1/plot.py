import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    np.random.seed(1)
    years = np.arange(2010, 2020)
    temperature = np.random.uniform(15, 35, 10)
    humidity = np.random.uniform(40, 80, 10)
    pollution = np.random.uniform(30, 100, 10)

    fig = plt.figure(figsize=(1188 / 120, 708 / 120), dpi=120)
    ax = fig.add_axes([84.25 / 1188, (708 - 637.75) / 708, 1091.0 / 1188, 567.75 / 708])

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
    ax.set_ylim(0, 150)
    ax.set_yticks(np.arange(0, 151, 25))

    ax.legend(loc='upper right', fontsize=12, frameon=False)
    ax.grid(True, linestyle='--', alpha=0.5)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    fig.savefig('render.png', dpi=120)
    plt.close(fig)


if __name__ == '__main__':
    main()
