import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main():
    plt.rcParams.update(plt.rcParamsDefault)
    plt.rcParams["text.hinting"] = "default"

    labels = [
        "Electronics",
        "Clothing",
        "Home & Kitchen",
        "Books",
        "Toys & Games",
    ]
    sizes = [35, 20, 15, 10, 20]
    colors = [
        "#33a02c",  # Electronics (green)
        "#e31a1c",  # Clothing (red)
        "#ff7f00",  # Home & Kitchen (orange)
        "#6a3d9a",  # Books (purple)
        "#b15928",  # Toys & Games (brown)
    ]
    explode = (0.1, 0, 0, 0, 0.1)

    dpi = 120
    fig, ax = plt.subplots(figsize=(948 / dpi, 712 / dpi), dpi=dpi)

    wedges, _, _ = ax.pie(
        sizes,
        explode=explode,
        colors=colors,
        autopct="%1.1f%%",
        pctdistance=0.6,
        shadow={"ox": -0.012, "oy": -0.012},
        startangle=90,
    )

    ax.axis("equal")
    ax.set_title("Distribution of Sales by Category", fontsize=16, pad=25.0)
    ax.legend(
        wedges,
        labels,
        loc="upper right",
        fontsize=10,
        labelspacing=0.44,
        borderpad=0.38,
        borderaxespad=0.5,
    )

    fig.subplots_adjust(
        left=13.0 / 948,
        right=935.0 / 948,
        bottom=12.5 / 712,
        top=1.0 - 73.5 / 712,
    )

    fig.savefig("render.png", dpi=dpi)
    plt.close(fig)


if __name__ == "__main__":
    main()
