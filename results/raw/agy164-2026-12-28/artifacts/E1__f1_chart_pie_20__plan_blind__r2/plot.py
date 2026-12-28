import matplotlib.pyplot as plt


def main():
    labels = [
        "Electronics",
        "Clothing",
        "Home & Kitchen",
        "Books",
        "Toys & Games",
    ]
    sizes = [35, 20, 15, 10, 20]
    colors = [
        "#33a02c",
        "#e31a1c",
        "#ff7f00",
        "#6a3d9a",
        "#b15928",
    ]
    explode = (0.1, 0, 0, 0, 0.1)

    fig, ax = plt.subplots(figsize=(8, 6), dpi=120)
    wedges, texts, autotexts = ax.pie(
        sizes,
        explode=explode,
        colors=colors,
        autopct="%1.1f%%",
        shadow={"ox": -0.012, "oy": -0.012},
        startangle=90,
    )
    ax.axis("equal")
    ax.set_title("Distribution of Sales by Category", fontsize=16, y=1.05)
    ax.legend(wedges, labels, loc="upper right", labelspacing=0.37)

    plt.tight_layout()
    plt.savefig("render.png", dpi=120, bbox_inches="tight", pad_inches=0.103)
    plt.close(fig)


if __name__ == "__main__":
    main()
