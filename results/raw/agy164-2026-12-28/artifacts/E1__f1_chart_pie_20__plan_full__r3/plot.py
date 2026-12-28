import matplotlib.pyplot as plt

categories = [
    "Electronics",
    "Clothing",
    "Home & Kitchen",
    "Books",
    "Toys & Games",
]
sales = [35, 20, 15, 10, 20]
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
    sales,
    explode=explode,
    colors=colors,
    autopct="%1.1f%%",
    shadow={"ox": -0.0125, "oy": -0.0125},
    startangle=90,
)

ax.axis("equal")
ax.set_title("Distribution of Sales by Category", fontsize=16, y=1.051)
ax.legend(wedges, categories, loc="upper right", fontsize=10, labelspacing=0.37)

plt.tight_layout()
plt.savefig("render.png", dpi=120, bbox_inches="tight")
plt.close(fig)
