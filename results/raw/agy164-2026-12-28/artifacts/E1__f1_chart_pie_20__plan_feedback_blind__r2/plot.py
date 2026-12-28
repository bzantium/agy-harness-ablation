import matplotlib.pyplot as plt

plt.rcParams['text.hinting'] = 'none'

labels = ['Electronics', 'Clothing', 'Home & Kitchen', 'Books', 'Toys & Games']
sizes = [35, 20, 15, 10, 20]
colors = ['#33a02c', '#e31a1c', '#ff7f00', '#6a3d9a', '#b15928']
explode = [0.1, 0, 0, 0, 0.1]

fig, ax = plt.subplots(figsize=(8, 6), dpi=120)
ax.pie(
    sizes,
    explode=explode,
    colors=colors,
    autopct='%1.1f%%',
    shadow=True,
    startangle=90,
)
ax.axis('equal')
ax.set_title('Distribution of Sales by Category', fontsize=16, y=1.05)
ax.legend(labels, loc='upper right')

plt.tight_layout()
plt.savefig('render.png', bbox_inches='tight', dpi=120)
plt.close(fig)
