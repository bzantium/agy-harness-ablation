import matplotlib.pyplot as plt
import numpy as np


def main():
    years = np.arange(2010, 2020)

    temperature = np.array([
        23.135, 29.229, 14.826, 20.860, 17.757,
        16.670, 18.546, 21.735, 22.758, 25.598,
    ])
    humidity = np.array([
        56.719, 67.409, 48.165, 75.117, 41.091,
        66.796, 56.675, 62.321, 45.590, 47.918,
    ])
    pollution = np.array([
        85.000, 97.986, 51.989, 78.397, 95.000,
        92.655, 35.959, 32.746, 41.958, 91.609,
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

    ax.set_title("Environmental Trends Over Years", fontsize=16, pad=23)
    ax.set_xlabel("Years", fontsize=14)
    ax.set_ylabel("Environmental Metrics", fontsize=14)

    ax.set_xticks(years)
    ax.set_ylim(0, 150)
    ax.set_yticks(range(0, 151, 25))

    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(loc="upper right", frameon=False, fontsize=12)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.subplots_adjust(left=0.075, right=0.984, bottom=0.106, top=0.894)
    plt.savefig("render.png", dpi=120, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
