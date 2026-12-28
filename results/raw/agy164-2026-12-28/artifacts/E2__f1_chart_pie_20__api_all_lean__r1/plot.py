import matplotlib.pyplot as plt

categories = [
    "Electronics",
    "Clothing",
    "Home & Kitchen",
    "Books",
    "Toys & Games",
]
sales_share = [35.0, 20.0, 15.0, 10.0, 20.0]
colors = ["#33a02c", "#e31a1c", "#ff7f00", "#6a3d9a", "#b15928"]
explode = (0.1, 0, 0, 0, 0.1)

fig, ax = plt.subplots(figsize=(8, 6))

ax.pie(
    sales_share,
    explode=explode,
    colors=colors,
    autopct="%1.1f%%",
    shadow={"ox": -0.0115, "oy": -0.0115},
    startangle=90,
)
ax.axis("equal")
ax.set_title("Distribution of Sales by Category", fontsize=16, y=1.05)
ax.legend(categories, loc="upper right", labelspacing=0.38)

plt.tight_layout()
plt.savefig("render.png", dpi=120, bbox_inches="tight")
plt.close(fig)
