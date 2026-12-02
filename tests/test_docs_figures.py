import json
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "docs" / "img"))

import plot_ab
import plot_sources


def committed(name):
    return json.loads((ROOT / "docs" / "img" / f"{name}.json").read_text(encoding="utf-8"))


def test_words_per_source_matches_data():
    assert committed("words-per-source") == plot_sources.read()


def test_stressed_vowel_ab_matches_results():
    assert committed("stressed-vowel-ab") == plot_ab.read()
