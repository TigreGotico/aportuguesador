"""Stressed-vowel score of arm A and arm B, from benchmarks/results.json."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from plot_style import save

RESULTS = Path(__file__).parents[2] / "benchmarks" / "results.json"


def read():
    engines = json.loads(RESULTS.read_text(encoding="utf-8"))["engines"]
    return {
        name: {
            "raw word": arms["A_respelled"]["stressed_vowel_acc"],
            "respelling": arms["B_respelled"]["stressed_vowel_acc"],
        }
        for name, arms in engines.items()
    }


def draw(fig, theme, data):
    import numpy as np

    ax = fig.subplots()
    names = list(data)
    x = np.arange(len(names))
    for i, arm in enumerate(("raw word", "respelling")):
        bars = ax.bar(x + (i - 0.5) * 0.38, [data[n][arm] for n in names], 0.38,
                      color=theme["series"][i], label=arm)
        ax.bar_label(bars, fmt="%.3f", padding=2, fontsize=9)
    ax.set_xticks(x, names)
    ax.set_ylabel("Stressed vowel correct (share)")
    ax.set_ylim(0, 1)
    ax.grid(axis="x", visible=False)
    ax.legend()


if __name__ == "__main__":
    save("docs/img/stressed-vowel-ab", draw, read())
