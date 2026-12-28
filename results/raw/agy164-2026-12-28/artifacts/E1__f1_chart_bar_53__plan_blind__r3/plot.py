import matplotlib.pyplot as plt

plt.rcParams["text.hinting"] = "default"

words = [
    "small",
    "certain",
    "little",
    "fraction",
    "limited",
    "a",
    "day",
    "few",
    "new",
    "specific",
    "substantial",
    "tiny",
    "very",
    "single",
    "slight",
    "relatively",
    "moderate",
    "handful",
    "low",
]

human_distribution = [
    0.19,
    0.18,
    0.15,
    0.10,
    0.05,
    0.03,
    0.16,
    0.08,
    0.04,
    0.06,
    0.02,
    0.01,
    0.05,
    0.03,
    0.02,
    0.01,
    0.04,
    0.02,
    0.01,
]

model_distribution = [
    0.10,
    0.08,
    0.06,
    0.04,
    0.02,
    0.14,
    0.12,
    0.10,
    0.08,
    0.06,
    0.04,
    0.02,
    0.01,
    0.03,
    0.02,
    0.01,
    0.03,
    0.02,
    0.01,
]

fig, ax = plt.subplots(figsize=(10, 8))

ax.bar(
    words,
    human_distribution,
    color="lightsalmon",
    edgecolor="black",
    hatch="///",
    label="Human Distribution",
)
ax.bar(
    words,
    model_distribution,
    bottom=human_distribution,
    color="lightskyblue",
    edgecolor="black",
    alpha=0.5,
    hatch="..",
    label="Model Distribution",
)

ax.set_xlabel("Word")
ax.set_ylabel("Probability")
ax.set_title("Context: The human body can tolerate only a")
plt.xticks(rotation=90)
ax.legend()

plt.tight_layout()
plt.savefig("render.png", dpi=120, bbox_inches="tight")
plt.close(fig)
