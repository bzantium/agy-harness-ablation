import matplotlib.pyplot as plt


def main():
    plt.rcParams['text.hinting'] = 'none'

    labels = ['Electronics', 'Clothing', 'Home & Kitchen', 'Books', 'Toys & Games']
    sizes = [35, 20, 15, 10, 20]
    colors = ['#33a02c', '#e31a1c', '#ff7f00', '#6a3d9a', '#b15928']
    explode = (0.1, 0, 0, 0, 0.1)

    dpi = 120
    # Compensate for matplotlib 3.8 scaling Shadow(ox, oy) by dpi/72 so shadow shift matches -0.02 data units
    shadow_offset = -0.02 * 72 / dpi

    fig, ax = plt.subplots(figsize=(8, 6), dpi=dpi)
    ax.pie(
        sizes,
        explode=explode,
        colors=colors,
        autopct='%1.1f%%',
        shadow={'ox': shadow_offset, 'oy': shadow_offset},
        startangle=90,
    )
    ax.axis('equal')
    ax.set_title('Distribution of Sales by Category', fontsize=16, y=1.05)
    ax.legend(labels, loc='upper right')

    plt.tight_layout()
    plt.savefig('render.png', dpi=dpi, bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    main()
