import matplotlib.pyplot as plt

labels = ['Electronics', 'Clothing', 'Home & Kitchen', 'Books', 'Toys & Games']
sizes = [35, 20, 15, 10, 20]
colors = ['#33a02c', '#e31a1c', '#ff7f00', '#6a3d9a', '#b15928']
explode = (0.1, 0, 0, 0, 0.1)

fig, ax = plt.subplots(figsize=(8.0, 6.04), dpi=120)

ax.pie(
    sizes,
    explode=explode,
    colors=colors,
    autopct='%1.1f%%',
    shadow={'ox': -0.012, 'oy': -0.012},
    startangle=90,
)

ax.set_title('Distribution of Sales by Category', fontsize=16, pad=25)
ax.axis('equal')
ax.legend(labels, loc='upper right', labelspacing=0.38)

plt.tight_layout()
plt.savefig('render.png', dpi=120, bbox_inches='tight')
plt.close(fig)
