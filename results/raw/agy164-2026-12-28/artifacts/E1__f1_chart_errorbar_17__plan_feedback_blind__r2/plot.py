import matplotlib.pyplot as plt


def main():
    countries = ["United States", "Germany", "India", "Brazil", "Japan"]
    colors = ["#bebada", "#80b1d3", "#b3de69", "#fccde5", "#bc80bd"]

    enrollment_rates = [0.88, 0.65, 0.25, 0.36, 0.62]
    enrollment_errors = [0.03, 0.02, 0.05, 0.04, 0.03]

    student_teacher_ratios = [16, 15, 35, 20, 12]
    student_teacher_errors = [1.0, 0.5, 2.0, 1.5, 0.5]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6, 6))

    ax1.barh(
        countries,
        enrollment_rates,
        xerr=enrollment_errors,
        color=colors,
        capsize=3,
    )
    ax1.set_title("Higher Education Enrollment Rate")

    ax2.barh(
        countries,
        student_teacher_ratios,
        xerr=student_teacher_errors,
        color=colors,
        capsize=3,
    )
    ax2.set_title("Student-Teacher Ratio")

    plt.tight_layout()
    plt.savefig("render.png", dpi=120, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
