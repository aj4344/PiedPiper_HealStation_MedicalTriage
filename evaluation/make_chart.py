"""
Draw docs/images/language-gap.png from evaluation/results.json.

    pip install matplotlib
    python evaluation/make_chart.py
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
OUTPUT = HERE.parent / "docs" / "images" / "language-gap.png"
INK, MUTED = "#191919", "#666666"
LANGUAGES = [("parallel_en", "English"), ("parallel_hi", "Hindi"), ("parallel_mr", "Marathi")]
SERIES = [("hackathon", "Hackathon version", "#257de0"), ("revised", "Revised rules", "#f47230")]


def main():
    report = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    total = report["hackathon"]["results"]["parallel_en"]["total"]

    plt.rcParams.update({"font.size": 17, "text.color": INK})
    fig, ax = plt.subplots(figsize=(6, 5), dpi=200)
    width = 0.38
    for index, (key, label, colour) in enumerate(SERIES):
        xs = [i + (index - 0.5) * (width + 0.02) for i in range(len(LANGUAGES))]
        values = [report[key]["results"][name]["flagged"] for name, _ in LANGUAGES]
        bars = ax.bar(xs, values, width, color=colour, label=label)
        ax.bar_label(bars, padding=3, fontsize=19, fontweight="bold")

    ax.set_xticks(range(len(LANGUAGES)), [name for _, name in LANGUAGES])
    ax.set_ylim(0, total + 1)
    ax.set_yticks([])
    ax.tick_params(length=0, pad=8)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    fig.suptitle(f"Emergencies caught, out of {total}", fontsize=20, fontweight="bold", y=0.965)
    fig.legend(loc="upper center", bbox_to_anchor=(0.5, 0.895), ncol=2, frameon=False,
               fontsize=15, handlelength=1, columnspacing=1.2)
    fig.subplots_adjust(left=0.03, right=0.97, bottom=0.1, top=0.77)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT, facecolor="white")


if __name__ == "__main__":
    main()
