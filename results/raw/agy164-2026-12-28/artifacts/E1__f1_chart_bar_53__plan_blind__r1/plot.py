import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def main():
    words = [
        'small',
        'certain',
        'little',
        'fraction',
        'limited',
        'a',
        'day',
        'few',
        'new',
        'specific',
        'substantial',
        'tiny',
        'very',
        'single',
        'slight',
        'relatively',
        'moderate',
        'handful',
        'low',
    ]

    human_probs = [
        0.19, 0.18, 0.15, 0.10, 0.05,
        0.03, 0.16, 0.08, 0.04, 0.06,
        0.02, 0.01, 0.05, 0.03, 0.02,
        0.01, 0.04, 0.02, 0.01,
    ]

    model_probs = [
        0.10, 0.08, 0.06, 0.04, 0.02,
        0.14, 0.12, 0.10, 0.08, 0.06,
        0.04, 0.02, 0.01, 0.03, 0.02,
        0.01, 0.03, 0.02, 0.01,
    ]

    x = np.arange(len(words))

    fig, ax = plt.subplots(figsize=(10, 8), dpi=120)

    ax.bar(
        x,
        human_probs,
        color='lightsalmon',
        edgecolor='black',
        hatch='///',
        label='Human Distribution',
    )
    ax.bar(
        x,
        model_probs,
        bottom=human_probs,
        color='lightskyblue',
        edgecolor='black',
        hatch='..',
        alpha=0.5,
        label='Model Distribution',
    )

    ax.set_xticks(x)
    ax.set_xticklabels(words, rotation=90)
    ax.set_xlabel('Word')
    ax.set_ylabel('Probability')
    ax.set_title('Context: The human body can tolerate only a')
    ax.legend()

    plt.tight_layout()
    fig.savefig('render.png', dpi=120, bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    main()
