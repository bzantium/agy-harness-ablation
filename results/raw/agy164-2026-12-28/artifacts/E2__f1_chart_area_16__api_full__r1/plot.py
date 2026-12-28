import matplotlib.pyplot as plt
import numpy as np


def main():
    years = np.arange(2010, 2020)

    temperature = np.array([
        23.16, 29.26, 14.86, 20.88, 17.78,
        16.69, 18.56, 21.75, 22.77, 25.62,
    ])
    humidity = np.array([
        56.71, 67.45, 48.17, 75.15, 41.12,
        66.79, 56.71, 62.37, 45.65, 47.91,
    ])
    pollution = np.array([
        90.00, 98.18, 52.02, 78.22, 110.00,
        92.95, 36.09, 32.74, 41.81, 91.38,
    ])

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

    ax.set_title("Environmental Trends Over Years", fontsize=16, y=1.05)
    ax.set_xlabel("Years", fontsize=14)
    ax.set_ylabel("Environmental Metrics", fontsize=14)

    ax.set_xticks(years)
    ax.set_yticks(np.arange(0, 151, 25))
    ax.set_ylim(0, 150)

    ax.grid(True, linestyle="--", alpha=0.5)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax.legend(loc="upper right", fontsize=12, frameon=False)

    plt.tight_layout()
    plt.savefig("render.png", dpi=120, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
