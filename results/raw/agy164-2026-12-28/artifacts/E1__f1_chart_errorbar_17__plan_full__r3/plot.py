import matplotlib.pyplot as plt


def main():
    countries = ["United States", "Germany", "India", "Brazil", "Japan"]

    enrollment_rate = [0.88, 0.65, 0.25, 0.36, 0.62]
    enrollment_err = [0.03, 0.02, 0.05, 0.04, 0.03]

    student_teacher_ratio = [16, 15, 35, 20, 12]
    student_teacher_err = [1.0, 0.5, 2.0, 1.5, 0.5]

    colors = ["#bebada", "#80b1d3", "#b3de69", "#fccde5", "#bc80bd"]

    fig, axes = plt.subplots(2, 1, figsize=(6, 6), dpi=120)

    axes[0].barh(
        countries,
        enrollment_rate,
        xerr=enrollment_err,
        color=colors,
        capsize=3,
    )
    axes[0].set_title("Higher Education Enrollment Rate")

    axes[1].barh(
        countries,
        student_teacher_ratio,
        xerr=student_teacher_err,
        color=colors,
        capsize=3,
    )
    axes[1].set_title("Student-Teacher Ratio")

    plt.tight_layout()
    plt.savefig("render.png", dpi=120, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
