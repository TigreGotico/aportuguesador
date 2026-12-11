"""Words in each data file, from aportuguesador/data/*.json."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from plot_style import save

DATA = Path(__file__).parents[2] / "aportuguesador" / "data"
ORDER = ("portal", "priberam", "parreira1969", "assis2007", "wikipron", "wiktionary", "adapted", "assis2007", "espindola2014", "aulete")


def read():
    return {name: len(json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))) for name in ORDER}


def draw(fig, theme, data):
    ax = fig.subplots()
    names = list(data)[::-1]
    values = [data[n] for n in names]
    bars = ax.barh([f"{n}.json" for n in names], values, color=theme["series"][0])
    ax.bar_label(bars, padding=3)
    ax.set_xlabel("Words (entries)")
    ax.set_xlim(0, max(values) * 1.12)
    ax.grid(axis="y", visible=False)


if __name__ == "__main__":
    save("docs/img/words-per-source", draw, read(), height=2.9)
