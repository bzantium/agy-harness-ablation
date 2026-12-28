import matplotlib.pyplot as plt
import numpy as np


def main():
    years = np.arange(2010, 2020)

    # Stacked environmental metrics extracted from target.png
    temperature = np.array([
        23.14, 29.26, 14.85, 20.87, 17.78,
        16.68, 18.55, 21.74, 22.77, 25.59,
    ])
    humidity = np.array([
        56.72, 67.45, 48.17, 75.16, 41.12,
        66.79, 56.71, 62.37, 45.64, 47.94,
    ])
    pollution = np.array([
        95.14, 98.22, 52.03, 78.23, 116.10,
        92.98, 36.11, 32.75, 41.83, 91.38,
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

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(loc="upper right", frameon=False, fontsize=12)

    plt.tight_layout()
    fig.savefig("render.png", dpi=120, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
