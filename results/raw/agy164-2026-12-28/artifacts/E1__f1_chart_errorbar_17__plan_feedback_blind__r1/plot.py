import matplotlib.pyplot as plt


def main():
    countries = ['United States', 'Germany', 'India', 'Brazil', 'Japan']
    colors = ['#bebada', '#80b1d3', '#b3de69', '#fccde5', '#bc80bd']

    enrollment_rate = [0.88, 0.65, 0.25, 0.36, 0.62]
    enrollment_err = [0.03, 0.02, 0.05, 0.04, 0.03]

    student_teacher_ratio = [16.0, 15.0, 35.0, 20.0, 12.0]
    ratio_err = [1.0, 0.5, 2.0, 1.5, 0.5]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6, 6))

    ax1.barh(
        countries,
        enrollment_rate,
        xerr=enrollment_err,
        color=colors,
        capsize=3,
    )
    ax1.set_title('Higher Education Enrollment Rate')

    ax2.barh(
        countries,
        student_teacher_ratio,
        xerr=ratio_err,
        color=colors,
        capsize=3,
    )
    ax2.set_title('Student-Teacher Ratio')

    plt.tight_layout()
    fig.savefig('render.png', dpi=120, bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    main()
